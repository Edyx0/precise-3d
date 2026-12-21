"""Bone records of the four-way test <-> binary glTF, so that Motion Ground can read and bake them.

  takes.py glb  TAKE.csv OUT.glb          every transform of the record as a node, one animation at 60 fps
  takes.py csv  TAKE.csv IN.glb OUT.csv   the record again with the poses of IN.glb (nodes matched by name, sampled at the record's frames)
  takes.py diff A.csv B.csv               largest difference in position (mm) and rotation (degrees) between two records

Unity is left-handed, glTF right-handed: x of a position changes sign, y and z of a quaternion change sign.
"""
import json
import struct
import sys

import numpy as np

FPS = 60.0


def read(path):
    lines = open(path).read().split('\n')
    paths = [h.strip('[]') for h in lines[0].split(',')[2:]]
    rows = [l.split(',') for l in lines[1:] if l]
    return paths, [r[:2] for r in rows], np.array([[float(v) for v in r[2:]] for r in rows]).reshape(len(rows), len(paths), 7)


def flip(d):
    d = d.copy()
    d[..., 0] *= -1
    d[..., 4] *= -1
    d[..., 5] *= -1
    return d


def unique(paths):
    """Node names: the last part of the path; a name used twice (the two foot shadows) gets its number added."""
    last = [p.split('/')[-1] or 'Actor' for p in paths]
    return [n if last.count(n) == 1 else '%s %d' % (n, i) for i, n in enumerate(last)]


def glb(src, out):
    paths, _, d = read(src)
    d = flip(d)
    names = unique(paths)
    nodes = [{'name': n, 'translation': d[0, i, :3].tolist(), 'rotation': d[0, i, 3:].tolist()} for i, n in enumerate(names)]
    latest = {}                                          # the record lists parents before children; two children may share a path
    for i, p in enumerate(paths):
        if p:
            nodes[latest[p.rpartition('/')[0]]].setdefault('children', []).append(i)
        latest[p] = i
    blob, views, accessors, samplers, channels = bytearray(), [], [], [], []

    def add(a, kind, bounds=False):
        a = np.ascontiguousarray(a, '<f4')
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes})
        acc = {'bufferView': len(views) - 1, 'componentType': 5126, 'count': len(a), 'type': kind}
        if bounds:
            acc['min'], acc['max'] = [float(a.min())], [float(a.max())]
        accessors.append(acc)
        blob.extend(a.tobytes())
        return len(accessors) - 1

    times = add(np.arange(len(d)) / FPS, 'SCALAR', True)
    for i in range(len(paths)):
        q = d[:, i, 3:].copy()
        for f in range(1, len(q)):                       # keep neighbouring quaternions on the same side
            if q[f] @ q[f - 1] < 0:
                q[f] *= -1
        for path, data, kind in (('translation', d[:, i, :3], 'VEC3'), ('rotation', q, 'VEC4')):
            samplers.append({'input': times, 'output': add(data, kind), 'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers) - 1, 'target': {'node': i, 'path': path}})
    doc = {'asset': {'version': '2.0', 'generator': 'four-way test'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': nodes,
           'animations': [{'name': 'take', 'samplers': samplers, 'channels': channels}], 'buffers': [{'byteLength': len(blob)}], 'bufferViews': views, 'accessors': accessors}
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    blob += b'\0' * (-len(blob) % 4)
    with open(out, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(blob)))
        f.write(struct.pack('<I4s', len(text), b'JSON') + text)
        f.write(struct.pack('<I4s', len(blob), b'BIN\0') + bytes(blob))
    print('wrote', out, len(d), 'frames', len(paths), 'nodes')


def load(path):
    raw = open(path, 'rb').read()
    n = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + n])
    return doc, raw[28 + n:]


def accessor(doc, blob, i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    width = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
    assert a['componentType'] == 5126 and 'byteStride' not in v, 'plain float accessors expected'
    start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(blob, '<f4', a['count'] * width, start).reshape(a['count'], width).astype(float)


def csv(src, baked, out, clip=0):
    paths, heads, d = read(src)
    doc, blob = load(baked)
    by_name = {n.get('name'): i for i, n in enumerate(doc['nodes'])}
    anim = doc['animations'][clip]
    t = np.arange(len(d)) / FPS
    new, touched = flip(d), set()
    slot = {n: i for i, n in enumerate(unique(paths))}
    for ch in anim['channels']:
        name = doc['nodes'][ch['target']['node']].get('name')
        if name not in slot:
            continue
        s = anim['samplers'][ch['sampler']]
        assert s.get('interpolation', 'LINEAR') == 'LINEAR', s
        x, y = accessor(doc, blob, s['input'])[:, 0], accessor(doc, blob, s['output'])
        k = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 2)
        u = np.clip((t - x[k]) / np.maximum(x[k + 1] - x[k], 1e-9), 0, 1)[:, None]
        a, b = y[k], y[k + 1]
        if ch['target']['path'] == 'rotation':
            b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b)
            v = a + (b - a) * u
            new[:, slot[name], 3:] = v / np.linalg.norm(v, axis=1, keepdims=True)
        elif ch['target']['path'] == 'translation':
            new[:, slot[name], :3] = a + (b - a) * u
        touched.add(name)
    missing = [n for n in slot if n not in by_name]
    new = flip(new)
    with open(out, 'w') as f:
        f.write(open(src).readline())
        for h, r in zip(heads, new.reshape(len(new), -1)):
            f.write(','.join(h) + ',' + ','.join('%.6f' % v for v in r) + '\n')
    print('wrote', out, 'animated nodes', len(touched), 'of', len(slot), 'missing in glb', missing[:5], 'duration', float(accessor(doc, blob, anim['samplers'][0]['input']).max()))


def diff(a, b):
    pa, _, da = read(a)
    pb, _, db = read(b)
    n = min(len(da), len(db))
    da, db = da[:n], db[:n]
    pos = np.linalg.norm(da[..., :3] - db[..., :3], axis=2) * 1000
    qa, qb = (q / np.linalg.norm(q, axis=2, keepdims=True) for q in (da[..., 3:], db[..., 3:]))
    dot = np.abs((qa * qb).sum(2)).clip(0, 1)
    ang = np.degrees(2 * np.arccos(dot))
    i, j = np.unravel_index(pos.argmax(), pos.shape)
    k, m = np.unravel_index(ang.argmax(), ang.shape)
    print('frames %d | position: max %.3f mm (%s, frame %d) | rotation: max %.3f deg (%s, frame %d)' % (n, pos.max(), pa[j] or 'Actor', i, ang.max(), pa[m] or 'Actor', k))
    changed = sorted(((ang[:, c].max(), pos[:, c].max(), pa[c].split('/')[-1] or 'Actor') for c in range(len(pa))), reverse=True)[:8]
    print('most changed: ' + ', '.join('%s %.1f deg %.1f mm' % (n, a_, p_) for a_, p_, n in changed if a_ > 0.01 or p_ > 0.01))


if __name__ == '__main__':
    {'glb': glb, 'csv': csv, 'diff': diff}[sys.argv[1]](*sys.argv[2:])

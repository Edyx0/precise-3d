"""Give a finished head the face keys an expression needs, sized by its own mouth, brows and lids.

  Blender -b --factory-startup --python face_keys.py -- IN.blend OUT.blend HEAD BROWS [MOUSTACHE] [--sheet DIR]

HEAD, BROWS, MOUSTACHE are object names. HEAD must already have the shape keys Basis, blink_L, blink_R, browRaise and jawOpen, and BROWS browRaise.
The head faces -Y with Z up and X = 0 in its middle, in metres. IN is not changed. Added: smile_L, smile_R, sad, press, mouthWide, mouthRound,
browSad, browRaise_L, browRaise_R, eyeWide, squint. --sheet renders one picture per expression, to look at before anything is exported.
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index('--') + 1:]
SHEET = args.pop(args.index('--sheet') + 1) if '--sheet' in args else ''
IN, OUT, *names = [a for a in args if a != '--sheet']
assert os.path.abspath(IN) != os.path.abspath(OUT), 'write to a new file'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(IN))
head, brows = bpy.data.objects[names[0]], bpy.data.objects[names[1]]
tache = bpy.data.objects[names[2]] if len(names) > 2 else None
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bell = lambda d, r: np.exp(-(d / r) ** 2)


def co(o, k):
    a = np.empty(len(o.data.vertices) * 3); o.data.shape_keys.key_blocks[k].data.foreach_get('co', a); return a.reshape(-1, 3)


V = co(head, 'Basis'); JAW = np.linalg.norm(co(head, 'jawOpen') - V, axis=1)
tree = KDTree(len(V)); [tree.insert(v, i) for i, v in enumerate(V)]; tree.balance()
slit = V[[i for i in range(len(V)) for _, j, _ in tree.find_range(V[i], .0035) if abs(JAW[i] - JAW[j]) > .006]]      # where the lips meet: neighbours that the jaw takes apart
h = np.abs(slit[:, 0]).max(); zc = np.median(slit[np.abs(slit[:, 0]) < h * .4, 2]); ze = np.median(slit[np.abs(slit[:, 0]) > h * .85, 2]); front = slit[:, 1].min(); JM = JAW[np.abs(V[:, 0]) < h * .4].max()
print('mouth: half width %.1f mm, height %.4f m, corners %+.1f mm' % (h * 1000, zc, (ze - zc) * 1000))


def mouth(P, jaw):
    """The mouth keys at the points P; jaw: how far each goes with the lower lip (0..1)."""
    x, y, z = P.T; s = np.sign(x); ax = np.abs(x); face = 1 - sstep(front + 1.7 * h, front + 2.9 * h, y)
    c = bell((ax - h) / h, .58) * bell((z - ze) / h, .62) * face                                 # round the corner
    mid = bell(x / h, .72) * bell((z - zc) / h, .42) * face; up, low = mid * (1 - jaw), mid * jaw
    cheek = bell((ax - 1.35 * h) / h, .75) * bell((z - zc - 1.25 * h) / h, .7) * face; chin = bell(x / h, .9) * bell((z - zc + .75 * h) / h, .45) * face
    D = lambda dx, dy, dz: np.c_[s * dx, dy, dz] * h
    out = {'smile': D(.17 * c, .06 * c - .07 * cheek, .34 * c + .13 * cheek - .03 * low),
           'sad': D(-.02 * c, .03 * c - .03 * chin, -.30 * c + .09 * low + .05 * up + .05 * chin),
           'mouthWide': D(.24 * c, .09 * c, .03 * c + .04 * up - .05 * low),
           'mouthRound': D(-.42 * c, -.04 * c - .17 * (up + low), .04 * up - .06 * low),
           'press': D(.05 * c, .03 * c + .07 * (up + low), -.05 * c - .06 * up + .10 * low + .05 * chin)}
    side = sstep(-.35 * h, .35 * h, x)
    out['smile_L'], out['smile_R'] = out['smile'] * side[:, None], out['smile'] * (1 - side)[:, None]; del out['smile']
    return out


def brow(P, R):
    """Brow keys out of the head's own browRaise R, which already slides along the forehead."""
    ax = np.abs(P[:, 0]); inner = np.interp(ax, [0, .022, .045, .070, .095], [1.7, 1.7, .7, -.35, -.75]); side = sstep(-.012, .012, P[:, 0])[:, None]
    sad = R * inner[:, None]; sad[:, 0] -= np.sign(P[:, 0]) * .0016 * np.clip(inner, 0, 1) * np.clip(np.linalg.norm(R, axis=1) / .006, 0, 1)
    return {'browSad': sad, 'browRaise_L': R * side, 'browRaise_R': R * (1 - side)}


def add(o, keys):
    base = co(o, 'Basis')
    for name, D in keys.items():
        k = o.shape_key_add(name=name, from_mix=False); k.data.foreach_set('co', (base + D).ravel()); k.value = 0


blink = (co(head, 'blink_L') - V) + (co(head, 'blink_R') - V); down = blink[:, 2] < 0
keys = mouth(V, np.clip(JAW / JM, 0, 1)); keys.update(brow(V, co(head, 'browRaise') - V))
keys['eyeWide'] = np.where(down[:, None], -.24, -.10) * blink; keys['squint'] = np.where(down[:, None], .16, .75) * blink
add(head, keys); B = co(brows, 'Basis'); add(brows, brow(B, co(brows, 'browRaise') - B))
if tache: T = co(tache, 'Basis'); add(tache, {k: d * (1, 1, .8) for k, d in mouth(T, np.zeros(len(T))).items()})

assert all(len(o.data.shape_keys.key_blocks) >= 12 for o in (head,)), 'the head did not get its keys'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), copy=True, compress=True)
print('saved', OUT)

LOOKS = {
    'neutral': {},
    'amused': dict(smile_L=.75, smile_R=.75, squint=.45, browRaise=.2),
    'doubt': dict(browRaise_L=.95, browFrown=.45, squint=.4, sad=.35, press=.3),
    'shock': dict(browRaise=.8, browSad=.5, eyeWide=1.2, jawOpen=.6, mouthRound=.3),
    'hurt': dict(browSad=1, sad=.9, blink_L=.28, blink_R=.28),
    'anger': dict(browFrown=1.1, browSad=-.6, squint=.6, press=.8, sad=.3),
    'ah': dict(jawOpen=.75), 'ee': dict(jawOpen=.35, mouthWide=1), 'oo': dict(jawOpen=.3, mouthRound=1),
}
if SHEET:
    os.makedirs(SHEET, exist_ok=True)
    s = bpy.context.scene
    s.render.engine = 'BLENDER_WORKBENCH'
    s.display.shading.light = 'STUDIO'
    s.display.shading.color_type = 'TEXTURE'
    cam = bpy.data.objects.new('face_keys_cam', bpy.data.cameras.new('face_keys_cam'))
    s.collection.objects.link(cam)
    s.camera, cam.data.lens = cam, 85
    middle = Vector((0, front * .3, zc + 1.3 * 2 * h))
    cam.location = middle + Vector((.55, -1.05, .04))
    cam.rotation_euler = (middle - cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x = s.render.resolution_y = 420
    for name, mix in LOOKS.items():
        for o in filter(None, (head, brows, tache)):
            for k in o.data.shape_keys.key_blocks[1:]:
                k.slider_min, k.slider_max, k.value = -2, 2, mix.get(k.name, 0)
        s.render.filepath = os.path.join(os.path.abspath(SHEET), name + '.png')
        bpy.ops.render.render(write_still=True)
    print('looks in', SHEET)

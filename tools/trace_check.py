"""Find what the eye sees in a movement from a per-frame trace, without rendering anything.

The trace is a CSV with a header: a time column `t` (seconds) and, per point, three columns NAME_x, NAME_y, NAME_z in metres
(hips, head, footL, footR, ...). Any other column (a knee angle in degrees, say) can be read with `rough`.

  trace_check.py jerk  TRACE POINT [--warn 3.5]         change of velocity from one frame to the next, in mm, scaled to 60 fps
  trace_check.py rough TRACE COLUMN [--top 7]           how far each sample lies off a smooth curve through its neighbours
  trace_check.py slide TRACE FOOT [--up y] [--lift 0.02] [--slow 0.3] [--usual]
                                                        horizontal travel of a foot while it is low and slower than --slow m/s, per stance;
                                                        --usual takes the floor from the foot's usual low height (its 10th percentile), not its lowest
                                                        sample, which one dip through the floor would spoil; spans under 0.2 s are then left out
  trace_check.py selftest

Thresholds for `jerk` were measured on three human characters walking at 60 fps: a clean walk stayed under 2.4 mm, a reviewer
called about 5 mm "shaking", 3.5 mm and above is worth a look. They are a starting point, not a law.
"""
import csv
import sys

import numpy as np


def load(path):
    rows = list(csv.DictReader(open(path)))
    if not rows:
        sys.exit('empty trace: ' + path)
    out = {}
    for k in rows[0]:
        try:
            out[k] = np.array([float(r[k]) for r in rows])
        except (TypeError, ValueError):
            pass                                         # a column of words (a state name): not a measurement
    step = np.diff(out['t'])
    if step.max() > 1.5 * np.median(step):
        print('warning: uneven sampling (a gap of %.3f s where %.3f s is usual): a dropped frame reads as a jolt' % (step.max(), np.median(step)))
    return out


def point(d, name):
    try:
        return np.stack([d[name + '_' + a] for a in 'xyz'], 1)
    except KeyError:
        sys.exit('no point %r in the trace; columns: %s' % (name, ', '.join(d)))


def fps(t):
    return 1.0 / np.median(np.diff(t))


def jerk(t, p):
    """Per frame and axis: |change of the per-frame step| in mm (a second difference, not physical jerk), scaled as if
    sampled at 60 fps. Needs evenly spaced samples."""
    return np.abs(np.diff(p, 2, axis=0)) * 1000 * (fps(t) / 60) ** 2


def spacing(frames):
    """Peaks one step cycle apart point at the walk loop; a single peak points at a join between two clips."""
    if len(frames) < 3:
        return 'one or two peaks, too few for a pattern: look at what changes at that moment (often a join between two clips)'
    gaps = np.diff(frames)
    gaps = gaps[gaps > 3]
    if len(gaps) >= 2 and gaps.std() < 0.15 * gaps.mean():
        return 'every %.0f frames: regular, so look in the step cycle first (loop seam, height table, weight change)' % gaps.mean()
    return 'irregular: split the movement into its parts (the clip alone, each correction alone) and measure each'


def rough(s):
    """Distance of each sample from the smooth curve through the two samples before and the two after it (the first and
    last two samples have no such neighbours and read 0)."""
    r = np.zeros(len(s))
    r[2:-2] = s[2:-2] - (4 * (s[1:-3] + s[3:-1]) - (s[:-4] + s[4:])) / 6
    return r


def stances(t, p, up=1, lift=0.02, slow=0.3, usual=False):
    """Spans where the foot is within `lift` metres of its lowest height and slower than `slow` m/s (a low swinging
    foot is not a stance); yields (start, end, travel in mm)."""
    h = p[:, up]
    flat = np.delete(p, up, 1)
    speed = np.r_[0, np.linalg.norm(np.diff(flat, axis=0), axis=1) / np.diff(t)]
    down = (h < (np.percentile(h, 10) if usual else h.min()) + lift) & (speed < slow)
    i = 0
    while i < len(t):
        if down[i]:
            j = i
            while j + 1 < len(t) and down[j + 1]:
                j += 1
            if j - i >= 3 and (not usual or t[j] - t[i] > 0.2):
                yield t[i], t[j], np.linalg.norm(np.diff(flat[i:j + 1], axis=0), axis=1).sum() * 1000
            i = j + 1
        else:
            i += 1


def opt(a, name, default):
    return type(default)(a[a.index(name) + 1]) if name in a else default


def main(a):
    if a[0] == 'selftest':
        return selftest()
    d = load(a[1])
    t = d['t']
    if a[0] == 'jerk':
        j, warn = jerk(t, point(d, a[2])), opt(a, '--warn', 3.5)
        for k, axis in enumerate('xyz'):
            print('%s %s: median %.2f  max %.2f mm at t=%.2f' % (a[2], axis, np.median(j[:, k]), j[:, k].max(), t[j[:, k].argmax() + 1]))
        bad = np.where(j.max(1) > warn)[0] + 1
        print('%d frames above %.1f mm' % (len(bad), warn) + (': t = ' + ' '.join('%.2f' % t[i] for i in bad[:20]) if len(bad) else ''))
        if len(bad):
            print(spacing(bad))
    elif a[0] == 'rough':
        r = np.abs(rough(d[a[2]]))
        inner = r[2:-2] if len(r) > 4 else r
        worst = np.sort(np.argsort(-r)[:opt(a, '--top', 7)])
        print('%s: mean %.2f  worst %.2f at t = %s' % (a[2], inner.mean(), r.max(), ' '.join('%.2f' % t[i] for i in worst)))
    elif a[0] == 'slide':
        up = 'xyz'.index(opt(a, '--up', 'y'))
        all_mm = []
        for s, e, mm in stances(t, point(d, a[2]), up, opt(a, '--lift', 0.02), opt(a, '--slow', 0.3), '--usual' in a):
            all_mm.append(mm)
            print('%s on the ground %.2f to %.2f s: travels %.1f mm' % (a[2], s, e, mm))
        print('median %.1f mm, worst %.1f mm over %d stances' % (np.median(all_mm), max(all_mm), len(all_mm)) if all_mm else 'no stance found: check --up, --lift and --slow')
    else:
        sys.exit(__doc__)


def selftest():
    t = np.arange(240) / 60.0
    hips = np.stack([0.02 * np.sin(t * 6), 0.9 + 0.01 * np.sin(t * 12), 1.2 * t], 1)
    assert jerk(t, hips).max() < 2.4, 'a smooth walk must stay under the clean-walk mark'
    popped = hips.copy()
    popped[120:, 1] += 0.008                                   # the body jumps 8 mm in one frame
    j = jerk(t, popped)
    assert j.max() > 5 and abs(j[:, 1].argmax() + 1 - 120) <= 1, 'an 8 mm jump must be found at its frame'
    assert jerk(t[::2], hips[::2]).max() < 2.4, 'the same walk at 30 fps must read the same'
    knee = 30 + 20 * np.sin(t * 6)
    knee[100] += 8
    assert np.abs(rough(knee)).argmax() == 100 and abs(np.abs(rough(knee)).max() - 8) < 0.5
    foot = np.stack([np.zeros(240), np.where(np.sin(t * 6) > 0, 0.1 * np.sin(t * 6), 0), np.cumsum(np.where(np.sin(t * 6) > 0, 0.02, 0.0005))], 1)
    worst = max(mm for _, _, mm in stances(t, foot))               # defaults: the low part of the swing must not count
    assert 10 < worst < 20, worst                               # 0.5 mm a frame over about 31 frames
    dipped = foot.copy()
    dipped[5, 1] = -0.05                                         # one sample through the floor
    assert not list(stances(t, dipped)) and len(list(stances(t, dipped, usual=True))) >= 3
    assert spacing(np.array([10, 77, 144, 211])).startswith('every 67')
    assert spacing(np.array([120])).startswith('one or two')
    import io
    import os
    import tempfile
    import contextlib
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'run.csv')
        with open(path, 'w') as f:
            f.write('t,state,hips_x,hips_y,hips_z\n' + ''.join('%.4f,walk,0,0.9,%.5f\n' % (i / 60.0, i / 60.0) for i in range(40) if i != 20))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            trace = load(path)
        assert 'state' not in trace and 'uneven sampling' in out.getvalue()
    print('trace_check: ok')


if __name__ == '__main__':
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)

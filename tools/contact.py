"""The way out for a point of a hand or forearm that is inside a body or a piece of furniture, and a sweep that shows its hard edges.

Each shape returns metres to move, along ONE fixed direction per obstacle: 0 at the first touch, growing smoothly from there.
y is up, x to the side, z ahead. Port the three functions to your engine; tune the shapes here, where a sweep takes no time.

  contact.py sweep rod|trunk|seat [--step 0.001]   way out per millimetre along a line through the shape (CSV)
  contact.py selftest
"""
import argparse

import numpy as np

UP, AHEAD = np.array([0., 1, 0]), np.array([0., 0, 1])


def smooth(x):
    x = min(1., max(0., x))
    return x * x * (3 - 2 * x)


def rod(p, r, a, b, ra, rb, way):
    """Thigh or other forearm: a tapered rod from a to b. A point of radius r leaves it along `way` (thigh: UP, arm: AHEAD)."""
    limb = b - a
    t = min(1., max(0., np.dot(p - a, limb) / np.dot(limb, limb)))
    along = limb / np.linalg.norm(limb)
    way = way - along * np.dot(way, along)               # square to the limb
    clear = np.linalg.norm(way)
    if clear < 1e-6:
        return np.zeros(3)                               # the limb points along the way out: there is none
    way /= clear
    d, reach = p - (a + limb * t), ra + (rb - ra) * t + r
    on = np.dot(d, way)
    off = np.linalg.norm(d - way * on)
    if off >= reach:
        return np.zeros(3)
    out = max(0., np.sqrt(reach * reach - off * off) - on)
    return way * out * smooth((reach - off) / .03) * smooth((on / reach + 1) / .5) * smooth(clear / .35)


def trunk(p, r, low, tall, wide, deep):
    """An upright oval, `low` = middle of the hips. The point leaves it sideways, away from the middle; both ends fade out."""
    d, a, b = p - low, wide + r, deep + r
    t, n = d[1] / tall, np.array([d[0] / (a * a), d[2] / (b * b)])
    q = d[0] * n[0] + d[2] * n[1]
    if q >= 1 or not -.17 < t < 1.02:
        return np.zeros(3)
    n = np.array([0., 1]) if np.linalg.norm(n) < 1e-6 else n / np.linalg.norm(n)
    A, B = n[0] ** 2 / (a * a) + n[1] ** 2 / (b * b), d[0] * n[0] / (a * a) + d[2] * n[1] / (b * b)
    out = (-B + np.sqrt(max(0., B * B - A * (q - 1)))) / A * smooth((1.02 - t) / .12) * smooth((t + .17) / .12)
    return np.array([n[0], 0, n[1]]) * out


def seat(p, r, middle, half):
    """A cushion or the arm of a couch: a box that is left upwards. A narrow one takes hold over 1.2 cm at its side, a wide one over 3."""
    d = p - middle
    side = min(half[0] + r - abs(d[0]), half[2] + r - abs(d[2]))
    out = half[1] + r - d[1]
    if side <= 0 or out <= 0 or d[1] < -half[1] - r:
        return np.zeros(3)
    return UP * out * smooth(side / (.012 if half[0] < .1 else .03))


LINES = {   # a line through each shape: function of the point, from, to
    'rod': (lambda p: rod(p, .012, np.array([0., .5, 0]), np.array([0., .5, .42]), .085, .06, UP), (-.15, .53, .2), (.15, .53, .2)),
    'trunk': (lambda p: trunk(p, .012, np.array([0., .9, 0]), .5, .17, .12), (.1, .75, .08), (.1, 1.45, .08)),
    'seat': (lambda p: seat(p, .012, np.array([0., .3, 0]), np.array([.095, .3, .45])), (-.15, .57, 0), (.15, .57, 0)),
}


def sweep(name, step=.001):
    f, a, b = LINES[name]
    a, b = np.array(a), np.array(b)
    n = int(round(np.linalg.norm(b - a) / step))
    return [(i * step, *f(a + (b - a) * i / n)) for i in range(n + 1)]


def selftest():
    for name in LINES:
        ways = np.array(sweep(name))[:, 1:]
        assert np.abs(ways[0]).max() == 0 and np.abs(ways[-1]).max() == 0, name + ': what touches nothing is not moved'
        assert np.linalg.norm(ways, axis=1).max() > .01, name + ': the line has to go through the shape'
        jump = np.linalg.norm(np.diff(ways, axis=0), axis=1).max()
        assert jump < .006, f'{name}: a hard edge, {jump * 1000:.1f} mm of way out in one millimetre'
    a, b, p = np.array([0., .5, 0]), np.array([0., .5, .42]), np.array([.01, .53, .2])
    assert np.abs(rod(p + rod(p, .012, a, b, .085, .06, UP), .012, a, b, .085, .06, UP)).max() < 1e-6, 'one step has to lead out'
    assert np.abs(rod(p, .012, a, b, .085, .06, AHEAD)).max() == 0, 'no way out along the limb itself'
    print('ok')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('what', choices=['sweep', 'selftest'])
    cli.add_argument('shape', nargs='?', choices=list(LINES), default='rod')
    cli.add_argument('--step', type=float, default=.001)
    a = cli.parse_args()
    if a.what == 'selftest':
        selftest()
    else:
        print('metres,x,y,z')
        for row in sweep(a.shape, a.step):
            print(','.join(f'{v:.4f}' for v in row))

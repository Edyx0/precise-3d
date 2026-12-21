"""Measuring tools for building a character from its drawn sheet (python 3 with Pillow and numpy).

SHEET is the drawing. SIDE is a picture with the drawing in its upper half and a render of the model in its lower half, same
size and same framing, one column per view.

  sheet_tools.py crop   SHEET x0,y0,x1,y1 SCALE OUT [STEP]     enlarged piece with the sheet's own pixel grid on it
  sheet_tools.py dark   SHEET x0,y0,x1,y1 SCALE OUT [STEP]     the same with the dark tones lifted: lock edges in dark hair
  sheet_tools.py pair   SIDE x0,y0,x1,y1 SCALE OUT X0 Y0 VIEW [COL]  the same piece of sheet and model side by side, cut from a SIDE picture
      (X0 and Y0: where the first view starts on the sheet; VIEW 0 front, 1 three-quarter, 2 profile, 3 back; COL: width of one view in SIDE, default 700)
  sheet_tools.py mirror SHEET f0,f1 b0,b1 y0,y1                front view against the mirrored back view: the best overlap a model can reach
  sheet_tools.py points SIDE POINTS.json X0 Y0                 colour of sheet and model at named points {"nose tip": [x, y], ...} (sheet pixels)
  sheet_tools.py overlap SIDE [COL]                            per view: how much the figure in the sheet half and in the model half cover each other (1 = same outline)
  sheet_tools.py selftest
"""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw

nums = lambda s: tuple(int(v) for v in s.split(','))
rgb = lambda p: Image.open(p).convert('RGB')


def crop(im, box, s, out, step=50):
    c = im.crop(box).resize((int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)), Image.LANCZOS)
    d = ImageDraw.Draw(c, 'RGBA')
    for k, size in ((0, c.height), (1, c.width)):
        for v in range((box[k] // step + 1) * step, box[k + 2], step):
            a = (v - box[k]) * s
            d.line([(a, 0), (a, size)] if k == 0 else [(0, a), (size, a)], fill=(0, 90, 255, 90))
            d.text((a + 2, 2) if k == 0 else (2, a + 1), str(v), fill=(255, 0, 0))
    c.save(out)


def dark(im):
    a = np.asarray(im).astype(float)
    return Image.fromarray(np.where(a.mean(2, keepdims=True) < 115, np.clip((a - 15) / 75, 0, 1) ** .8 * 255, a * .6 + 90).astype('u1'))


def figure(a):
    """True where a pixel is not the near-white, colourless background."""
    a = a.astype(float)
    return ~((a.max(2) - a.min(2) < 24) & (a.min(2) > 168))


def halves(path):
    im = rgb(path)
    return im, im.height // 2


def main(a):
    if a[0] in ('crop', 'dark'):
        im = rgb(a[1])
        crop(dark(im) if a[0] == 'dark' else im, nums(a[2]), float(a[3]), a[4], int(a[5]) if len(a) > 5 else 50)
    elif a[0] == 'pair':
        im, h = halves(a[1])
        col = 700 if len(a) < 9 else int(a[8])
        x0, y0, x1, y1 = nums(a[2])
        X, Y, s = int(a[5]), int(a[6]), float(a[3])
        k = int(a[7]) * col if len(a) > 7 else 0                       # which view of the sheet: 0 front, 1 three-quarter, 2 profile, 3 back
        w, t = int((x1 - x0) * s), int((y1 - y0) * s)
        o = Image.new('RGB', (2 * w + 8, t))
        for i in (0, 1):
            o.paste(im.crop((x0 - X + k, y0 - Y + i * h, x1 - X + k, y1 - Y + i * h)).resize((w, t), Image.LANCZOS), (i * (w + 8), 0))
        o.save(a[4])
    elif a[0] == 'mirror':
        m = np.asarray(rgb(a[1])).astype(float)
        m = figure(m)
        (f0, f1), (b0, b1), (y0, y1) = map(nums, a[2:5])
        F, B, best = m[y0:y1, f0:f1], m[y0:y1, b0:b1][:, ::-1], 0
        pad = 200                                            # both on one wide canvas, so nothing that sticks out is lost
        wide = np.zeros((F.shape[0], max(F.shape[1], B.shape[1]) + 2 * pad), bool)
        front = wide.copy()
        front[:, pad:pad + F.shape[1]] = F
        for s in range(-pad, pad + 1):
            back = wide.copy()
            back[:, pad + s:pad + s + B.shape[1]] = B
            best = max(best, (front & back).sum() / max(1, (front | back).sum()))
        print('front against mirrored back %.3f' % best)
    elif a[0] == 'points':
        im, h = halves(a[1])
        v, X, Y, D, E = np.asarray(im).astype(float), int(a[3]), int(a[4]), [], []
        for n, (x, y) in json.load(open(a[2])).items():
            g = [v[y - Y + o - 3:y - Y + o + 4, x - X - 3:x - X + 4].reshape(-1, 3).mean(0) for o in (0, h)]
            D.append(g[1].mean() - g[0].mean())
            E.append(np.linalg.norm(g[1] - g[0]))
            print(f'{n:20s} sheet {g[0].round().astype(int).tolist()} model {g[1].round().astype(int).tolist()} brightness {D[-1]:+.0f} colour {E[-1]:.0f}')
        # Brightness alone lets a wrong hue pass (red against green reads 0), so the distance in colour is given as well.
        print('mean |brightness difference| %.0f, mean colour distance %.0f' % (np.abs(D).mean(), np.mean(E)))
    elif a[0] == 'overlap':
        im, h = halves(a[1])
        m, col = figure(np.asarray(im)), int(a[2]) if len(a) > 2 else 700
        for k in range(max(1, im.width // col)):
            s, o = m[:h, k * col:(k + 1) * col], m[h:2 * h, k * col:(k + 1) * col]
            print('view %d overlap %.3f' % (k, (s & o).sum() / max(1, (s | o).sum())))
    elif a[0] == 'selftest':
        selftest()
    else:
        sys.exit(__doc__)


def selftest():
    import shutil
    import tempfile
    d = tempfile.mkdtemp()
    sheet = Image.new('RGB', (400, 200), (250, 250, 250))
    p = ImageDraw.Draw(sheet)
    p.ellipse((40, 40, 140, 160), fill=(90, 60, 40))                # front view
    p.ellipse((240, 40, 340, 160), fill=(60, 40, 30))               # back view, same outline
    sheet.save(d + '/sheet.png')
    crop(sheet, (0, 0, 200, 200), 2, d + '/crop.png', 50)
    assert Image.open(d + '/crop.png').size == (400, 400)
    assert dark(sheet).size == sheet.size
    side = Image.new('RGB', (200, 400), (250, 250, 250))
    side.paste(sheet.crop((0, 0, 200, 200)), (0, 0))
    side.paste(sheet.crop((200, 0, 400, 200)), (0, 200))
    side.save(d + '/side.png')
    json.dump({'middle': [90, 100]}, open(d + '/points.json', 'w'))
    for args, want in ((['mirror', d + '/sheet.png', '0,200', '200,400', '0,200'], '1.000'), (['overlap', d + '/side.png', '200'], 'view 0 overlap 1.000'), (['points', d + '/side.png', d + '/points.json', '0', '0'], 'brightness -20 colour 37')):
        import io
        import contextlib
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(args)
        assert want in out.getvalue(), (args[0], out.getvalue())
    main(['pair', d + '/side.png', '40,40,140,160', '2', d + '/pair.png', '0', '0', '0', '200'])
    assert Image.open(d + '/pair.png').size == (408, 240)
    narrow, broad = np.zeros((4, 9), bool), np.zeros((4, 9), bool)
    narrow[:, 3:6], broad[:, 2:7] = True, True
    Image.fromarray(np.where(np.hstack([narrow, broad])[..., None], 40, 250).astype('u1').repeat(3, 2)).save(d + '/two.png')
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        main(['mirror', d + '/two.png', '0,9', '9,18', '0,4'])
    assert '0.600' in out.getvalue(), out.getvalue()      # three columns inside five, never 1
    red_green = Image.new('RGB', (20, 40), (250, 0, 0))
    red_green.paste((0, 250, 0), (0, 20, 20, 40))
    red_green.save(d + '/rg.png')
    json.dump({'p': [10, 10]}, open(d + '/p.json', 'w'))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        main(['points', d + '/rg.png', d + '/p.json', '0', '0'])
    assert 'brightness +0 colour 354' in out.getvalue(), out.getvalue()
    shutil.rmtree(d)
    print('sheet_tools: ok')


if __name__ == '__main__':
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)

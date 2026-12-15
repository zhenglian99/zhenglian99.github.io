"""Draw the leaf's paper, Xuan paper (the comment at --xf in src/styles/global.css), into public/tex/.

The outputs are committed, so a normal build never runs this. Run it again to change the paper:
  python3 scripts/xuan_paper.py                 (writes public/tex/xuan-*.webp)
  python3 scripts/xuan_paper.py --preview DIR   (also writes, for checking: each tile 3 x 3, to look for seams, and the
                                                 three laid over one another as the browser lays them, by day and night)
  python3 scripts/xuan_paper.py --out DIR       (writes the tiles to DIR instead of public/tex/)
Needs: pip install numpy pillow (Pillow built with WebP).

Xuan paper lying on a desk under a low light from the upper left, as three tiles laid one over another. Each is
seamless: every noise and every fibre is drawn on a torus, so it runs on across the tile's edges into the next tile.
  formation  the clouds of denser and thinner paper a sheet shows when it is held up to the light, a few millimetres to a
             few centimetres across (at the page's scale a CSS pixel is about 0.2 mm): flocs where the fibres clump,
             gathered into clouds, over a slower unevenness. Where the sheet is thinner the desk shows through a
             little, so the paper there takes a little of the desk's tone (the theme's ink); where it is denser, a little
             less. It has no detail finer than about 6px, so it is stored at one pixel to 4 CSS px, and the browser's
             smooth enlargement draws it as it was drawn. Opaque: the paper colour is in it, set so that with the two
             tiles over it the sheet's mean is the paper colour.
  tooth      the surface as a low light shows it: the ends and bends of the fine fibres standing a little proud of it
             catch the light, each with a hair of shadow on its far side. At 2 device pixels to the CSS px; translucent.
  fibres     a sparse scatter of fine short fibres lying on the surface, lighter than the sheet, each with the thin
             shadow it casts, fading in and out along its length where it dips into the sheet. At 2 device pixels to
             the CSS px; translucent.
The three sizes (1196, 151 and 607 CSS px) have no common factor, so they line up again only every 1196 x 151 x 607 px.
By night the same sheet in the night's tones: the thin places take the night desk's tone (lighter), and the light
still comes from the upper left, on the navy sheet.
Lengths in the code are in the pixels of the tile being drawn (device pixels for the tooth and fibres, stored pixels
for the formation); the comments give them in millimetres of paper. The random seeds are fixed, so a run gives the
same pixels, and with the same Pillow (libwebp) the same files.
The sizes here (FORM, TOOTH, FIB, SCALE, FQ) are written out again in global.css, at --xf (body::before, twice, and
.ur-roll): change them together.
"""
import argparse
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'tex'

# The sizes, in CSS px: the tooth and fibres are drawn at SCALE device pixels to the CSS px, the formation at 1 to FQ.
FORM, TOOTH, FIB = 1196, 151, 607
SCALE = 2
FQ = 4   # the formation is stored at one pixel to 4 CSS px

THEMES = {
    # paper, ink (the desk is the paper with 3.5% of the ink), the colour of the light on it, the colour of its shadows
    'light': dict(paper=(244, 238, 226), ink=(28, 37, 51), lit=(255, 252, 244), shade=(92, 88, 82)),
    'dark': dict(paper=(22, 29, 41), ink=(244, 238, 226), lit=(150, 160, 176), shade=(6, 8, 13)),
}
# How strong each part is, in 8-bit levels of the paper (about, at one standard deviation, or at a fibre's brightest).
# The formation by day about 1.25, so the clouds are just seen at reading distance (at 1 they are barely there; past
# 1.5 the sheet reads as mottled parchment); by night less, as a level is a larger step in the dark. The fibres are
# what says Xuan paper when one looks: strong enough to be seen on a sharp screen at reading distance, still lighter
# than the sheet, their shadows a third as strong, so they never read as hairs or dirt.
AMP = {
    'light': dict(form=1.25, tooth=3.0, tooth_sh=1.6, fib=9.5, fib_sh=3.0),
    'dark': dict(form=0.85, tooth=2.4, tooth_sh=1.0, fib=8.0, fib_sh=2.0),
}


def luma(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def freqs(n):
    f = np.fft.fftfreq(n)
    return np.hypot(f[None, :], f[:, None])


def blur(a, sigma):
    """Gaussian blur on the torus (sigma in pixels of a)."""
    n = a.shape[0]
    k = np.exp(-2 * (np.pi * sigma * freqs(n)) ** 2)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * k))


def band(rng, n, lo, hi, slope=1.0):
    """Seamless noise with wavelengths between lo and hi pixels, falling off as 1/f**slope, unit deviation."""
    f = freqs(n)
    f[0, 0] = 1
    amp = f ** -slope
    amp *= 1 / (1 + (f * lo) ** 8)            # soft low-pass at wavelength lo
    amp *= (f * hi) ** 4 / (1 + (f * hi) ** 4)   # soft high-pass at wavelength hi
    amp[0, 0] = 0
    a = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * amp))
    return (a - a.mean()) / a.std()


def norm(a):
    return (a - a.mean()) / a.std()


def splat(acc, xs, ys, w):
    """Add w at the points (xs, ys) into acc, bilinearly, wrapping round the edges."""
    n = acc.shape[0]
    x0 = np.floor(xs).astype(np.int64)
    y0 = np.floor(ys).astype(np.int64)
    fx, fy = xs - x0, ys - y0
    for dx, dy, ww in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        np.add.at(acc, ((y0 + dy) % n, (x0 + dx) % n), w * ww)


def fibres(rng, n, count, length, bend, step=0.5, dip=0.35):
    """Fibres as density on the torus: count curves, each of the given length (a pair: the range, in pixels),
    curving by up to bend radians over its length; each is drawn as points every step pixels, weighted so that it
    tapers at its ends and (dip) fades in and out along its length, as a fibre does that dips into the sheet."""
    acc = np.zeros((n, n))
    L = rng.uniform(*length, count)
    x0, y0 = rng.uniform(0, n, count), rng.uniform(0, n, count)
    th0 = rng.uniform(0, np.pi, count)
    kappa = rng.uniform(-bend, bend, count) / L
    # each fibre in its own row of points, so all are drawn at once
    m = int(np.ceil(L.max() / step)) + 1
    s = np.arange(m)[None, :] * step                  # distance along the fibre
    live = s <= L[:, None]
    wig = np.cumsum(rng.normal(0, 0.035, (count, m)), axis=1) * np.sqrt(step)   # a little wander
    th = th0[:, None] + kappa[:, None] * s + wig
    xs = x0[:, None] + np.cumsum(np.cos(th) * step, axis=1)
    ys = y0[:, None] + np.cumsum(np.sin(th) * step, axis=1)
    u = s / L[:, None]
    w = np.clip(np.sin(np.pi * np.clip(u, 0, 1)) * 1.6, 0, 1)   # tapered ends
    if dip:
        ph = rng.uniform(0, 2 * np.pi, (count, 2))
        fq = rng.uniform(0.5, 1.6, (count, 1))
        v = 0.5 + 0.35 * np.sin(2 * np.pi * fq * u + ph[:, :1]) + 0.15 * np.sin(4.3 * np.pi * u + ph[:, 1:])
        w = w * (dip + (1 - dip) * np.clip(v, 0, 1))
    w = w * live
    splat(acc, xs[live], ys[live], w[live] * step)
    return acc


def formation(rng):
    """The clouds, at one stored pixel to FQ CSS px: + is denser, - thinner; unit deviation, mean 0."""
    n, q = FORM // FQ, FQ
    # flocs: where the fibres clump, 3 to 10 mm across, soft (lengths in stored pixels)
    flocs = blur(fibres(rng, n, 2400, (20 / q, 80 / q), 1.8, step=0.5, dip=0), 6 / q)
    # clouds of them, 7 mm to 3.5 cm, and the slower unevenness of the sheet, to 14 cm; the flocs lead, so the clouds
    # are fleecy, made of the flocs, not smooth blots
    mid = band(rng, n, 35 / q, 170 / q, 0.8)
    slow = band(rng, n, 170 / q, 700 / q, 1.0)
    return norm(0.75 * norm(flocs) + 0.5 * mid + 0.3 * slow)


def tooth(rng):
    """The surface, at SCALE px per CSS px: (lit, shade), each 0 to about 1. Not a relief to be lit but what such a
    relief shows under a low light: the ends and bends of fibres standing a little proud of the surface catch it,
    each with a hair of shadow on its far side; between them the surface is even."""
    n = TOOTH * SCALE
    m = fibres(rng, n, 3600, (3, 12), 0.6, step=0.5, dip=0.3)   # 0.3 to 1.2 mm long, about 4 to the square mm
    lit = np.clip(blur(m, 0.55) / 0.75, 0, 1)
    sh = np.clip(blur(np.roll(m, (1, 1), (0, 1)), 0.7) / 0.55, 0, 1)
    return lit, np.clip(sh - lit, 0, 1)


def fibre_layer(rng):
    """The scatter of fibres lying on the surface, at SCALE px per CSS px: (body, shadow), each 0 to about 1."""
    n = FIB * SCALE
    # about one to every 7 x 7 mm of paper: some bundles, 4 to 12 mm long, and finer, fainter ones
    raw = fibres(rng, n, 90, (40, 120), 0.7, step=0.5, dip=0.35) + 0.55 * fibres(rng, n, 200, (24, 80), 0.9, step=0.5, dip=0.25)
    body = np.clip(blur(raw, 0.6) / 0.7, 0, 1.2)  # about 1.5 device px across: one pixel wide is lost on a sharp screen
    # the thin shadow each casts down and to the right, away from the light, where the fibre itself is not
    sh = np.clip(blur(np.roll(raw, (1, 1), (0, 1)), 0.8) / 0.5, 0, 1)
    sh = np.clip(sh - body, 0, 1)
    return body, sh


def encode(theme, delta):
    """A translucent tile that moves the paper by delta levels: toward the light's colour where delta > 0 and toward
    the shadow's where < 0, as straight RGBA."""
    t = THEMES[theme]
    p, lit, dk = np.array(t['paper'], float), np.array(t['lit'], float), np.array(t['shade'], float)
    up, down = luma(lit) - luma(p), luma(p) - luma(dk)
    a = np.where(delta > 0, delta / up, -delta / down)
    a = np.clip(a, 0, 1)
    rgb = np.where(delta[..., None] > 0, lit, dk)
    a8 = np.round(a * 255).astype(np.uint8)
    out = np.dstack([rgb.astype(np.uint8), a8])
    out[a8 == 0, :3] = 0
    return Image.fromarray(out, 'RGBA')


def shift(theme, img):
    """How far, on average, a translucent tile moves the paper it lies on (per channel)."""
    p = np.array(THEMES[theme]['paper'], float)
    a = np.asarray(img).astype(float)
    return (a[..., 3:] / 255 * (a[..., :3] - p)).reshape(-1, 3).mean(0)


def form_tile(theme, c, offset):
    """The opaque formation tile: the paper moved along the ink axis, thinner (c < 0) toward the desk's tone; its mean
    is the paper's less offset (what the layers over it add on average), so the finished sheet's mean is the paper."""
    t = THEMES[theme]
    p, ink = np.array(t['paper'], float), np.array(t['ink'], float)
    axis = (ink - p) / abs(luma(ink) - luma(p))   # one level of lightness toward the ink
    # In whole levels, so the tile has a dozen colours, all on the axis; but dithered (error diffusion), so that once
    # the browser has enlarged it the clouds rise and fall smoothly, not in terraces a level high with square edges.
    # Diffusion keeps the mean; the phase puts the green levels (green is most of the lightness) on whole values, so
    # rounding them does not move it; red and blue, whose levels fall between whole values, are nudged till theirs
    # comes right too.
    target = p - offset
    ph = target[1] - np.round(target[1])
    k = diffuse(-c * AMP[theme]['form'] + ph)
    base = target.copy()
    for _ in range(4):
        rgb = np.clip(np.round(base + (k - ph)[..., None] * axis), 0, 255)
        base += target - rgb.reshape(-1, 3).mean(0)
    return Image.fromarray(rgb.astype(np.uint8), 'RGB')


def diffuse(v):
    """v rounded to whole numbers by Floyd-Steinberg error diffusion, wrapping round the tile's left and right."""
    n = v.shape[0]
    e, k = v.copy(), np.zeros_like(v)
    for y in range(n):
        row, nxt = e[y], (e[y + 1] if y + 1 < n else None)
        for x in range(n):
            q = round(row[x])
            k[y, x] = q
            err = row[x] - q
            if x + 1 < n:
                row[x + 1] += err * 7 / 16
            elif nxt is not None:                 # the row's last: on to the start of the next
                nxt[0] += err * 7 / 16
            if nxt is not None:
                nxt[(x - 1) % n] += err * 3 / 16
                nxt[x] += err * 5 / 16
                nxt[(x + 1) % n] += err / 16
    return k


def composite(tiles, w, h):
    """The paper as the browser lays it: formation (enlarged), then tooth and fibres, over w x h CSS px at SCALE."""
    form, tth, fib = tiles
    W, H = w * SCALE, h * SCALE
    f2 = form.resize((FORM * SCALE, FORM * SCALE), Image.BICUBIC)
    base = Image.new('RGBA', (W, H))
    for img, size in ((f2.convert('RGBA'), FORM * SCALE), (tth, TOOTH * SCALE), (fib, FIB * SCALE)):
        layer = Image.new('RGBA', (W, H))
        for y in range(0, H, size):
            for x in range(0, W, size):
                layer.paste(img, (x, y))
        base = Image.alpha_composite(base, layer)
    return base.convert('RGB')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--preview', type=pathlib.Path, metavar='DIR', help='also write check images (seams, the laid sheet) here')
    ap.add_argument('--out', type=pathlib.Path, default=OUT, metavar='DIR', help='where the tiles go (default: public/tex/)')
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    c = formation(np.random.default_rng(1196))
    t_lit, t_sh = tooth(np.random.default_rng(151))
    f_body, f_sh = fibre_layer(np.random.default_rng(607))
    for theme in THEMES:
        amp = AMP[theme]
        # in whole levels: half levels look the same and make the files half as large again
        tth = encode(theme, np.round(t_lit * amp['tooth'] - t_sh * amp['tooth_sh']))
        fib = encode(theme, np.round(f_body * amp['fib'] - f_sh * amp['fib_sh']))
        form = form_tile(theme, c, shift(theme, tth) + shift(theme, fib))
        form.save(args.out / f'xuan-form-{theme}.webp', lossless=True, quality=100, method=6)
        tth.save(args.out / f'xuan-tooth-{theme}.webp', lossless=True, quality=100, method=6)
        fib.save(args.out / f'xuan-fibre-{theme}.webp', lossless=True, quality=100, method=6)
        if args.preview:
            args.preview.mkdir(parents=True, exist_ok=True)
            tiles = [Image.open(args.out / f'xuan-{k}-{theme}.webp') for k in ('form', 'tooth', 'fibre')]
            tiles[0] = tiles[0].convert('RGB')
            sheet = composite(tiles, 1200, 900)
            sheet.save(args.preview / f'paper-{theme}.png')
            print(theme, 'mean', np.asarray(sheet).reshape(-1, 3).mean(0).round(2), 'paper', THEMES[theme]['paper'])
            for k, img in zip(('form', 'tooth', 'fibre'), tiles):
                w, h = img.size
                sheet = Image.new(img.mode, (w * 3, h * 3))
                for i in range(3):
                    for j in range(3):
                        sheet.paste(img, (i * w, j * h))
                sheet.save(args.preview / f'seams-{k}-{theme}.png')
    for f in sorted(args.out.glob('xuan-*.webp')):
        print(f.name, f.stat().st_size)


if __name__ == '__main__':
    main()

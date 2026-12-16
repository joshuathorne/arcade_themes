"""Drawing shared by this module's theme renderers: text masks, a painted word with outline and drop shadow,
the word fitted to a band on one line or two, and value noise. Not a renderer: theme_plugin.py skips files
that start with "_"."""
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WR = 4             # work resolution, pixels per final pixel


def rng(key):
    """A generator fixed by `key`, so each image's grain is the same on every run."""
    return np.random.default_rng(zlib.crc32(key.encode()))


def mask(font, text, px):
    """The text's coverage at `px` points, padded for its outline and shadow."""
    f = ImageFont.truetype(font, px)
    l, t, r, b = f.getbbox(text)
    pad = int(px * 0.3)
    im = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=255)
    return im


def grow(m, r):
    n = max(1, int(round(r)))
    return m.filter(ImageFilter.MaxFilter(2 * n + 1))


def shift(a, d):
    """`a` moved `d` pixels down and right."""
    out = np.zeros_like(a)
    out[d:, d:] = a[:a.shape[0] - d, :a.shape[1] - d]
    return out


def paint(m, top, bot, edge, shadow, outline, drop, lip=0.35):
    """Fill graded top to bottom over the glyph rows, an `edge` outline grown `outline` pixels, a hard
    `shadow` `drop` pixels down and right, and a light bevel `lip` along each stroke's upper edge."""
    a = np.asarray(m).astype(float) / 255
    o = np.asarray(grow(m, outline)).astype(float) / 255
    s = shift(o, int(round(drop)))
    h, w = a.shape
    rows = np.where(a.max(1) > 0.5)[0]
    y0, y1 = (rows.min(), rows.max()) if len(rows) else (0, h - 1)
    g = np.clip((np.arange(h)[:, None] - y0) / max(1, y1 - y0), 0, 1)
    fill = np.array(top, float)[None, None] * (1 - g[..., None]) + np.array(bot, float)[None, None] * g[..., None]
    upper = np.clip(a - shift(a, max(1, int(outline))), 0, 1)
    fill = fill + (255 - fill) * (lip * upper[..., None])

    rgb = np.zeros((h, w, 3))
    alpha = np.zeros((h, w))
    for layer, col in ((s, shadow), (o, edge)):
        rgb = rgb * (1 - layer[..., None]) + np.array(col, float)[None, None] * layer[..., None]
        alpha = np.maximum(alpha, layer)
    rgb = rgb * (1 - a[..., None]) + fill * a[..., None]
    alpha = np.maximum(alpha, a)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    return im.crop(im.getbbox())


def word(text, band_w, band_h, draw, px=64 * WR):
    """`draw(text, px)` -> RGBA, fitted to the band: one line, or two at the space nearest the middle when
    two lines come out larger."""
    one = draw(text, px)
    k1 = min(band_w / one.width, band_h / one.height)
    if " " in text and one.height * k1 < band_h * 0.62:
        cut = min((i for i, c in enumerate(text) if c == " "), key=lambda i: abs(i - len(text) / 2))
        lines = [draw(t, px) for t in (text[:cut], text[cut + 1:])]
        W = max(l.width for l in lines)
        gap = int(px * 0.06)
        two = Image.new("RGBA", (W, lines[0].height + gap + lines[1].height), (0, 0, 0, 0))
        two.alpha_composite(lines[0], ((W - lines[0].width) // 2, 0))
        two.alpha_composite(lines[1], ((W - lines[1].width) // 2, lines[0].height + gap))
        if min(band_w / two.width, band_h / two.height) > k1:
            one = two
    k = min(band_w / one.width, band_h / one.height)
    return one.resize((max(1, int(one.width * k)), max(1, int(one.height * k))), Image.LANCZOS)


def centered(img, size):
    """`img` in the middle of a transparent square canvas."""
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(img, ((size - img.width) // 2, (size - img.height) // 2))
    return canvas


def value_noise(r, h, w, cell, octaves=4):
    """Smooth noise in [-1, 1] from bicubic-upsampled random grids, halving the cell each octave."""
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        gh, gw = max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)
        g = Image.fromarray((r.random((gh, gw)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += (np.asarray(g).astype(float) / 127.5 - 1) * amp
        tot += amp
        amp *= 0.5
        cell = max(1.5, cell / 2)
    return out / tot

"""WASTELAND, the Ashes theme: terminal letters in pixels, orange as its names, red as the words it stresses, a
glow and a split of color as a signal breaks; the same pixels for the HUD; translucent navy panels with hairline
borders. Every image is drawn here from VT323 (SIL OFL 1.1,
fetch_fonts.py) on its own grid. Hooks: joshs_arcade_doom/tools/theme_plugin.py.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _shared as S  # noqa: E402

FONTS = os.environ.get("ARCADE_THEMES_FONTS", "E:/tmp/grim/fonts")
PIXEL = os.path.join(FONTS, "VT323-Regular.ttf")
GRID = 25          # VT323's dots to the em: its outlines stand on a 40-unit grid, so at 25 a dot is a pixel

BANGS = 1

TONES = {
    "normal": (np.array([255, 196, 120], float), np.array([232, 150, 52], float)),
    "high": (np.array([255, 150, 130], float), np.array([226, 52, 40], float)),
}
TONE = {"csh_perfect": "high", "csh_glorykill": "high", "csh_sawglorykill": "high", "csh_ripandtear": "high", "csh_newrecord": "high",
        "csh_parrykill": "high"}
EDGE = np.array([4, 10, 22], float)

WR = S.WR
def spaced(text, px):
    """Coverage of `text` in VT323 capitals at twice its grid, a pixel heavier, each pixel a whole square, about
    `px` tall; padded for a glow."""
    f = ImageFont.truetype(PIXEL, GRID * 2)
    t = text.upper()
    l, top, r, b = f.getbbox(t)
    im = Image.new("1", (r - l + 4, b - top + 4), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((2 - l, 2 - top), t, font=f, fill=1)
    a = np.asarray(im.convert("L")) > 0
    a = a | np.roll(a, 1, axis=1)
    k = max(1, int(round(px / (b - top))))
    m = Image.fromarray((a * 255).astype(np.uint8)).resize((im.width * k, im.height * k), Image.NEAREST)
    pad = int(px * 0.4)
    out = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0)
    out.paste(m, (pad, pad))
    return out


def lit(m, top, bot):
    """The letters in a top-to-bottom color, a thin dark outline, a glow of the color round them, and a
    one-pixel chromatic split: red a step left, blue a step right."""
    a = np.asarray(m).astype(float) / 255
    h, w = a.shape
    o = np.asarray(S.grow(m, 0.8 * WR)).astype(float) / 255
    glow = np.asarray(m.filter(ImageFilter.GaussianBlur(3.2 * WR))).astype(float) / 255
    glow = np.clip(glow * 1.8, 0, 1) * 0.75
    g = np.clip(np.arange(h)[:, None] / max(1, h - 1), 0, 1)
    fill = top[None, None] * (1 - g[..., None]) + bot[None, None] * g[..., None]

    rgb = bot[None, None] * glow[..., None]
    alpha = glow.copy()
    rgb = rgb * (1 - o[..., None]) + EDGE[None, None] * o[..., None]
    alpha = np.maximum(alpha, o)
    rgb = rgb * (1 - a[..., None]) + fill * a[..., None]
    alpha = np.maximum(alpha, a)
    split = int(round(0.8 * WR))
    left = np.roll(a, -split, 1)
    right = np.roll(a, split, 1)
    rgb[..., 0] = np.maximum(rgb[..., 0], 255 * left * 0.55 * (1 - a))
    rgb[..., 2] = np.maximum(rgb[..., 2], 255 * right * 0.55 * (1 - a))
    alpha = np.maximum(alpha, np.maximum(left, right) * 0.55)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    return im.crop(im.getbbox())


def _word(text, band_w, band_h, top, bot):
    return S.word(text, band_w, band_h, lambda t, px: lit(spaced(t, px), top, bot))


def callout(G, name, word, col):
    top, bot = TONES[TONE.get(name, "normal")]
    return S.centered(_word(word, G.BAND_W, G.BAND_H, top, bot), G.CANVAS)


def comic(G, text, fill, name):
    c = np.array(fill[:3], float)
    return S.centered(_word(text, G.mc.BAND_W, G.WORD_BAND_H, c + (255 - c) * 0.5, c), G.mc.CANVAS)


# The HUD face: VT323 on its grid, three units to its pixel, plain, so the ranges give it its green and amber.

FACE = ("ATWASTE", "ATWW")
TALL = 65
PIX = 3
BASE = 51
SPACE = 30
KERNING = 0
CURSOR = True      # wasteland.zs types its text in


def glyph(G, ch):
    f = ImageFont.truetype(PIXEL, GRID)
    adv = int(round(f.getlength(ch))) + 1
    rows = TALL // PIX + 1
    m = Image.new("1", (adv, rows), 0)
    d = ImageDraw.Draw(m)
    d.fontmode = "1"
    d.text((0, BASE // PIX), ch, font=f, fill=1, anchor="ls")
    m = m.convert("L").resize((adv * PIX, rows * PIX), Image.NEAREST).crop((0, 0, adv * PIX, TALL))
    a = np.asarray(m).astype(float) / 255
    return 255 * a, 255 * a


def icon(G, fa, name, cp, fill, hot):
    K, n = fa.SS, fa.SIZE
    sd = G.signed(fa.glyph_mask(cp), K)
    body = G.cover(sd, 0, K)
    c = np.array(fill[:3], float)
    m = Image.fromarray((body * 255).astype(np.uint8))
    im = lit(m, c + (255 - c) * (0.7 if hot else 0.4), c)
    out = Image.new("RGBA", (body.shape[1], body.shape[0]), (0, 0, 0, 0))
    out.alpha_composite(im.resize((min(im.width, out.width), min(im.height, out.height)), Image.LANCZOS),
                        ((out.width - min(im.width, out.width)) // 2, (out.height - min(im.height, out.height)) // 2))
    return out.resize((n, n), Image.LANCZOS)


def hit(G):
    """Four corner brackets, a terminal menu's cursor."""
    k = 8
    N = G.HIT * k
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    r, arm, w = 12 * k, 5 * k, 2 * k
    c = N // 2
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, y = c + sx * r, c + sy * r
        d.line([(x, y), (x - sx * arm, y)], fill=255, width=w)
        d.line([(x, y), (x, y - sy * arm)], fill=255, width=w)
    img = lit(m, TONES["normal"][0], TONES["normal"][1])
    return S.centered(img, max(N, img.width, img.height)).resize((G.HIT, G.HIT), Image.LANCZOS)


# Plates: translucent navy, a hairline border, and brighter ticks at the corners.

NAVY = np.array([12, 20, 38], float)
LINE = np.array([96, 150, 200], float)
TICK = np.array([150, 230, 255], float)


def plate(G, name, w, h, ins, scale):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    hair = max(1.0, 1.0 * scale)
    line = np.clip(1 - np.abs(edge - hair * 1.5) / hair, 0, 1)
    tick_len = min(ins[0], ins[1]) * 0.6
    near_x = np.minimum(xx, w - 1 - xx) < tick_len
    near_y = np.minimum(yy, h - 1 - yy) < tick_len
    tick = line * (near_x & near_y)
    rgb = NAVY[None, None] * np.ones((h, w, 1))
    rgb = rgb * (1 - line[..., None]) + LINE[None, None] * line[..., None]
    rgb = rgb * (1 - tick[..., None]) + TICK[None, None] * tick[..., None]
    alpha = np.where(line > 0, 140 + 115 * line, 196)
    alpha = np.where(edge < hair * 0.5, 0, alpha)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8), "RGBA")
    return G.nine_ready(im, ins, 8)

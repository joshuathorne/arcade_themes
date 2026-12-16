"""CASTLE, the Brutal Wolfenstein theme: its menus' flat yellow pixel lettering, set here in BLOCK
(_blockface.py, drawn for this module), edged and dropped in black to read over play; on marbled red plates with
a dark bevel.
Hooks and their contract: joshs_arcade_doom/tools/theme_plugin.py.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _shared as S  # noqa: E402

import _blockface as B  # noqa: E402

WORDS = {"csh_knife": "BLADE!"}
BANGS = 2

# Fill gradients, top to bottom, per tone; the outline and the drop shadow.
TONES = {
    "normal": ((249, 233, 0), (249, 233, 0)),
    "high": ((255, 255, 236), (255, 255, 236)),
}
TONE = {"csh_perfect": "high", "csh_glorykill": "high", "csh_sawglorykill": "high", "csh_ripandtear": "high", "csh_newrecord": "high",
        "csh_parrykill": "high"}
EDGE = (74, 22, 6)
SHADOW = (14, 4, 2)

WR = S.WR
OUTLINE = 1.6      # final pixels
DROP = 2.6         # final pixels, down and right


def block_mask(text, px):
    """`text` in BLOCK with its capitals `px` tall, each of its pixels a whole square; padded like S.mask."""
    k = max(1, int(round(px / 10)))
    cells = [B.GLYPHS.get(c) for c in text]
    w = sum((len(g[1][0]) if g else B.SPACE) + B.TRACK for g in cells)
    pad = int(px * 0.3)
    im = Image.new("L", (w * k + 2 * pad, B.ROWS * k + 2 * pad), 0)
    px_ = im.load()
    x = 0
    for g in cells:
        if not g:
            x += B.SPACE + B.TRACK
            continue
        top, rows = g
        for y, r in enumerate(rows):
            for i, v in enumerate(r):
                if v == "#":
                    for dy in range(k):
                        for dx in range(k):
                            px_[pad + (x + i) * k + dx, pad + (top + y) * k + dy] = 255
        x += len(rows[0]) + B.TRACK
    return im


def _word(text, band_w, band_h, top, bot):
    draw = lambda t, px: S.paint(block_mask(t, px), top, bot, EDGE, SHADOW, OUTLINE * WR, DROP * WR, lip=0)
    return S.word(text, band_w, band_h, draw)


def callout(G, name, word, col):
    top, bot = TONES[TONE.get(name, "normal")]
    return S.centered(_word(word, G.BAND_W, G.BAND_H, top, bot), G.CANVAS)


def comic(G, text, fill, name):
    """A beatdown word in its own color, flat as the menus letter."""
    c = tuple(int(v) for v in fill[:3])
    return S.centered(_word(text, G.mc.BAND_W, G.WORD_BAND_H, c, c), G.mc.CANVAS)


# The HUD face: white glyphs on a fixed baseline with the drop shadow baked in at luminance 0, so the
# theme's TEXTCOLO ranges color the letter and leave the shadow dark.

FACE = ("ATCASTLE", "ATWC")
TALL = 65
PIX = 4            # units to one BLOCK pixel
TOP = 12           # row of a capital's head
FACE_DROP = 4
SPACE = (B.SPACE + B.TRACK) * PIX
KERNING = 0


def glyph(G, ch):
    g = B.GLYPHS.get(ch)
    if not g:
        return np.zeros((TALL, SPACE)), np.zeros((TALL, SPACE))
    top, rows = g
    w = (len(rows[0]) + B.TRACK) * PIX + FACE_DROP
    a = np.zeros((TALL, w))
    for y, r in enumerate(rows):
        for i, v in enumerate(r):
            if v == "#":
                y0 = TOP + (top + y) * PIX
                a[y0:y0 + PIX, i * PIX:(i + 1) * PIX] = 1
    s = S.shift(a, FACE_DROP)
    L = 255 * a
    A = np.maximum(a, s * 0.9) * 255
    return L, A


# Element icons keep their element color; CASTLE adds the outline, the drop shadow and, when hot, a gold rim.

def icon(G, fa, name, cp, fill, hot):
    K, n = fa.SS, fa.SIZE
    sd = G.signed(fa.glyph_mask(cp), K)
    body = G.cover(sd, 0, K)
    edge = G.cover(sd, 1.4, K)
    d = int(round(1.6 * K))
    shadow = S.shift(edge, d)
    N = body.shape[0]
    g = np.clip(np.arange(N)[:, None] / N, 0, 1)
    c = np.array(fill[:3], float)
    face = (c + (255 - c) * 0.5)[None, None] * (1 - g[..., None]) + c[None, None] * g[..., None]
    rim = (G.cover(sd, 2.6, K) - edge).clip(0, 1) if hot else np.zeros_like(body)
    rgb = np.zeros((N, N, 3))
    alpha = np.zeros((N, N))
    for layer, col in ((shadow, SHADOW), (rim, (255, 214, 60)), (edge, EDGE)):
        rgb = rgb * (1 - layer[..., None]) + np.array(col, float)[None, None] * layer[..., None]
        alpha = np.maximum(alpha, layer)
    rgb = rgb * (1 - body[..., None]) + face * body[..., None]
    alpha = np.maximum(alpha, body)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    return im.resize((n, n), Image.LANCZOS)


def hit(G):
    """Four short gold arms on the diagonals, outlined and dropped like the lettering."""
    k = 8
    N = G.HIT * k
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    c = N / 2
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.line([(c + sx * 6 * k, c + sy * 6 * k), (c + sx * 14 * k, c + sy * 14 * k)], fill=255, width=3 * k)
    img = S.paint(m, (255, 244, 150), (240, 170, 30), EDGE, SHADOW, 1.2 * k, 1.6 * k)
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    out.alpha_composite(img, ((N - img.width) // 2, (N - img.height) // 2))
    return out.resize((G.HIT, G.HIT), Image.LANCZOS)


# Plates: a marbled red field inside a dark frame with a bevel, light on the upper left, dark on the lower right.

FIELD = np.array([142, 18, 14], float)
VEIN = np.array([92, 8, 6], float)
GLINT = np.array([196, 46, 30], float)
FRAME = np.array([52, 6, 4], float)
BEVEL_HI = np.array([232, 98, 62], float)
BEVEL_LO = np.array([40, 4, 2], float)


def plate(G, name, w, h, ins, scale):
    rng = S.rng("castle/plate/" + name)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    turb = S.value_noise(rng, h, w, 22 * scale)
    marble = np.abs(np.sin((xx * 0.06 + yy * 0.03) / scale + turb * 5.0))
    vein = np.clip(1 - marble * 3.2, 0, 1)
    glint = np.clip(S.value_noise(rng, h, w, 9 * scale, 3) * 1.6, 0, 1) * 0.35
    l, t, r, b = ins

    # The marble lives in the center, which stretches with the plate; it fades to the plain field at the inset,
    # the color the stretched edges carry, so no seam shows.
    inside = np.minimum(np.minimum(xx - l, w - 1 - r - xx), np.minimum(yy - t, h - 1 - b - yy))
    grain = np.clip(inside / (6 * scale), 0, 1)
    vein = vein * grain
    glint = glint * grain

    rgb = FIELD[None, None] * np.ones((h, w, 1))
    rgb = rgb * (1 - vein[..., None]) + VEIN[None, None] * vein[..., None]
    rgb = rgb * (1 - glint[..., None]) + GLINT[None, None] * glint[..., None]

    band = max(3, int(round(min(l, t) * 0.32)))
    dx = np.minimum(xx, w - 1 - xx)
    dy = np.minimum(yy, h - 1 - yy)
    edge = np.minimum(dx, dy)
    frame = (edge < band).astype(float)
    rgb = rgb * (1 - frame[..., None]) + FRAME[None, None] * frame[..., None]
    bev = band * 0.45
    upper_left = ((xx < w - 1 - xx) & (xx < band + bev)) | ((yy < h - 1 - yy) & (yy < band + bev))
    ring = ((edge >= band) & (edge < band + bev)).astype(float)
    hi = ring * upper_left
    lo = ring * (1 - upper_left)
    rgb = rgb * (1 - hi[..., None] * 0.7) + BEVEL_HI[None, None] * (hi[..., None] * 0.7)
    rgb = rgb * (1 - lo[..., None] * 0.8) + BEVEL_LO[None, None] * (lo[..., None] * 0.8)
    outer = (edge < 1.5).astype(float)
    rgb = rgb * (1 - outer[..., None]) + np.array([12, 2, 1], float)[None, None] * outer[..., None]

    alpha = np.full((h, w), 236.0)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8), "RGBA")
    return G.nine_ready(im, ins, 8, keep_center=True)

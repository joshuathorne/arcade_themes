"""DECAY, the Total Chaos theme: worn bone capitals spaced wide, as it titles its chapters, that the noise eats at
the edges; dried blood for the top states, the thin dotted marks of its HUD, and grained dark-rust glass. Every
image is drawn here from Barlow Condensed (SIL OFL 1.1, fetch_fonts.py). Hooks:
joshs_arcade_doom/tools/theme_plugin.py.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _shared as S  # noqa: E402

FONT = os.path.join(os.environ.get("ARCADE_THEMES_FONTS", "E:/tmp/grim/fonts"), "BarlowCondensed-Medium.ttf")
TRACK = 0.18       # extra room after a letter, in ems: Total Chaos's chapter cards

BANGS = 1

TONES = {
    "normal": ((240, 230, 206), (190, 174, 144)),
    "high": ((222, 62, 42), (140, 20, 12)),
}
TONE = {"csh_perfect": "high", "csh_glorykill": "high", "csh_sawglorykill": "high", "csh_ripandtear": "high", "csh_newrecord": "high",
        "csh_parrykill": "high"}
HALO = np.array([18, 8, 6], float)
# The hot tone's dried blood sits on a pale smear of bone, as blood on old paper; dark on dark would vanish.
HALO_HOT = np.array([214, 198, 170], float)

WR = S.WR


def worn(m, key, amount=0.55):
    """Coverage eaten at the edges: noise subtracts from the letter where it is thin, pits it inside."""
    a = np.asarray(m).astype(float) / 255
    h, w = a.shape
    r = S.rng("decay/" + key)
    n = S.value_noise(r, h, w, 2.2 * WR, 3)
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2 * WR))).astype(float) / 255
    edge = np.clip(1 - inner, 0, 1)
    a = np.clip(a - np.clip(n * amount + edge * 0.5 * amount, 0, 1) * (n > 0.05), 0, 1)
    pits = (S.value_noise(r, h, w, 1.1 * WR, 2) > 0.66)
    a[pits] *= 0.35
    return Image.fromarray((a * 255).astype(np.uint8))


def bone(m, top, bot, key, halo_rgb=HALO, halo_amount=0.7):
    """The worn letter graded top to bottom over a soft dark halo, with film grain in the fill."""
    w_m = worn(m, key)
    a = np.asarray(w_m).astype(float) / 255
    h, w = a.shape
    halo = np.asarray(m.filter(ImageFilter.GaussianBlur(2.6 * WR))).astype(float) / 255
    halo = np.clip(halo * 1.5, 0, 1) * halo_amount
    g = np.clip(np.arange(h)[:, None] / max(1, h - 1), 0, 1)
    fill = np.array(top, float)[None, None] * (1 - g[..., None]) + np.array(bot, float)[None, None] * g[..., None]
    grain = 1 + S.value_noise(S.rng("decay/grain/" + key), h, w, 0.8 * WR, 1) * 0.12
    fill = fill * grain[..., None]
    rgb = halo_rgb[None, None] * np.ones((h, w, 1))
    rgb = rgb * (1 - a[..., None]) + fill * a[..., None]
    alpha = np.maximum(halo, a)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    return im.crop(im.getbbox())


def spaced(text, px):
    """Coverage of `text` with TRACK after each letter; padded like S.mask."""
    f = ImageFont.truetype(FONT, px)
    gap = px * TRACK
    width = sum(f.getlength(c) for c in text) + gap * max(0, len(text) - 1)
    pad = int(px * 0.3)
    im = Image.new("L", (int(width) + 2 * pad, int(px * 1.3) + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    x = pad
    for c in text:
        d.text((x, pad + px), c, font=f, fill=255, anchor="ls")
        x += f.getlength(c) + gap
    return im


def _word(text, band_w, band_h, top, bot, key, hot=False):
    halo, amount = (HALO_HOT, 0.6) if hot else (HALO, 0.7)
    return S.word(text, band_w, band_h,
                  lambda t, px: bone(spaced(t.upper(), px), top, bot, key + "/" + t, halo, amount))


def callout(G, name, word, col):
    tone = TONE.get(name, "normal")
    top, bot = TONES[tone]
    return S.centered(_word(word, G.BAND_W, G.BAND_H, top, bot, name, tone == "high"), G.CANVAS)


def comic(G, text, fill, name):
    """A beatdown word in its own color drained halfway to bone, worn like the rest."""
    c = np.array(fill[:3], float) * 0.5 + np.array([226, 214, 190], float) * 0.5
    return S.centered(_word(text, G.mc.BAND_W, G.WORD_BAND_H, tuple(c + (255 - c) * 0.3), tuple(c * 0.8), name),
                     G.mc.CANVAS)


# The HUD face: the same condensed letters, clean, so figures stay readable over the grain.

FACE = ("ATDECAY", "ATDE")
TALL = 65
SIZE = 66
BASE = 52
SPACE = 18
KERNING = 1


def glyph(G, ch):
    f = ImageFont.truetype(FONT, SIZE * WR)
    adv = int(f.getlength(ch)) + 2 * WR
    m = Image.new("L", (adv, TALL * WR), 0)
    ImageDraw.Draw(m).text((WR, BASE * WR), ch, font=f, fill=255, anchor="ls")
    m = m.resize((max(1, adv // WR), TALL), Image.LANCZOS)
    a = np.asarray(m).astype(float) / 255
    return 255 * a, 255 * a


def icon(G, fa, name, cp, fill, hot):
    K, n = fa.SS, fa.SIZE
    sd = G.signed(fa.glyph_mask(cp), K)
    body = G.cover(sd, 0, K)
    c = np.array(fill[:3], float) * 0.6 + np.array([226, 214, 190], float) * 0.4
    m = Image.fromarray((body * 255).astype(np.uint8))
    top = tuple(c + (255 - c) * (0.45 if hot else 0.2))
    im = bone(m, top, tuple(c * 0.75), "icon/%s/%s" % (name, hot))
    N = body.shape[0]
    return S.centered(im.resize((min(im.width, N), min(im.height, N)), Image.LANCZOS), N).resize((n, n), Image.LANCZOS)


def hit(G):
    """Four dotted arms, as the thin dotted bars of Total Chaos's HUD."""
    k = 8
    N = G.HIT * k
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    c = N / 2
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for step in range(6, 15, 2):
            x, y = c + sx * step * k, c + sy * step * k
            d.ellipse([x - 1.1 * k, y - 1.1 * k, x + 1.1 * k, y + 1.1 * k], fill=255)
    halo = m.filter(ImageFilter.GaussianBlur(1.6 * k))
    a = np.asarray(m).astype(float) / 255
    hl = np.clip(np.asarray(halo).astype(float) / 255 * 1.6, 0, 1) * 0.7
    rgb = HALO[None, None] * np.ones((N, N, 1))
    rgb = rgb * (1 - a[..., None]) + np.array([236, 226, 204], float)[None, None] * a[..., None]
    im = Image.fromarray(np.dstack([rgb, np.maximum(a, hl) * 255]).astype(np.uint8), "RGBA")
    return im.resize((G.HIT, G.HIT), Image.LANCZOS)


# Plates: dark rust glass, darker toward the edge, with a faint bone line inside the border.

RUST = np.array([34, 18, 13], float)
LINE = np.array([150, 136, 112], float)


def plate(G, name, w, h, ins, scale):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    vign = np.clip(edge / (min(ins[0], ins[1]) * 0.9), 0, 1)
    hair = max(1.0, scale)
    line = np.clip(1 - np.abs(edge - min(ins[0], ins[1]) * 0.35) / hair, 0, 1) * 0.55
    rgb = RUST[None, None] * (0.55 + 0.45 * vign)[..., None]
    rgb = rgb * (1 - line[..., None]) + LINE[None, None] * line[..., None]
    alpha = 120 + 96 * vign
    alpha = np.maximum(alpha, line * 255)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8), "RGBA")
    return G.nine_ready(im, ins, 8)

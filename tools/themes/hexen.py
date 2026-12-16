"""GRIMOIRE, for Hexen and Heretic, after the PDA's GRIMOIRE theme: stone carving. Callouts and comic words in
Manufacturing Consent's small letters, cut in stone and lit from the upper left, with grain, pits, a dark lip and a
shadow, one "!"; the HUD face Texturina at Grimoire's GRIMTEXT weight, cut in light relief; icons as enamel in raised
gilt-bronze cells; a hitmarker of four bone-silver daggers; plates of carved stone with a gilt groove and iron-bossed
corner blocks cut with runes. Drawn from Manufacturing Consent and Texturina (SIL OFL 1.1, fetch_fonts.py) with the
helpers in _relief.py. Hooks: joshs_arcade_doom/tools/theme_plugin.py.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _relief as R  # noqa: E402

GR = R.GR
WR = R.WR

WORDS = {"csh_knife": "CLEAVE!", "csh_thrown": "HURLED!"}
BANGS = 1


# Callouts and comic words: Manufacturing Consent carved as Grimoire's GRIMHEXN headings. Blackletter capitals read
# as other letters, so every word is small letters, as in Grimoire.

PT = 220
WEIGHT = 2.5          # hi-res pixels the letter is grown by, so its hairlines hold at 1x


def mask(text, rng):
    # BASIC layout, as the shipped art was drawn: raqm applies the face's kerning and moves letters.
    font = ImageFont.truetype(os.path.join(R.FONTS, "ManufacturingConsent-Regular.ttf"), PT,
                              layout_engine=ImageFont.Layout.BASIC)
    l, t, r, b = font.getbbox(text)
    im = Image.new("L", (r - l + 40, b - t + 40), 0)
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=font, fill=255)
    a = R.word_dilate(np.asarray(im).astype(float), WEIGHT)
    im = Image.fromarray(a.astype(np.uint8))
    return im.crop(im.getbbox()), None


def paint(rng, a, col, foot):
    """A letter cut in stone and lit from the upper left, in the state's color."""
    h, w = a.shape
    hgt = GR.blur(a, 1.4 * WR) / 255 * 7 + R.word_noise(rng, h, w, 3 * WR, 3) * 0.45
    li, sp = GR.light(hgt, 1.0, 0.42)
    grain = 0.90 + R.word_noise(rng, h, w, 1.2 * WR, 3) * 0.22
    # Pits knocked out of the face.
    pits = np.clip((R.word_noise(rng, h, w, 1.5 * WR, 2) - 0.45) * 4, 0, 1) * 0.35
    c = np.array(col, float)
    base = c * 0.86 + 6
    hi = c * 0.4 + 150
    rgb = base[None, None] * (li * grain * (1 - pits))[..., None]
    rgb += hi[None, None] * (np.clip(li - 1.0, 0, 1) * 0.7 + sp * 0.45)[..., None]
    return rgb


LIP = (10, 6, 4)


def callout(G, name, word, col):
    return R.word("hexen/" + name, word.lower(), col, mask, paint, 2.4, LIP, 1.5, G.BAND_W, G.BAND_H, G.CANVAS)


def comic(G, text, fill, name):
    m = R.condensed(mask, G.mc.BAND_W, G.WORD_BAND_H)
    return R.word("hexen/comic/" + name, R.bangs(text, BANGS, lower=True), fill, m, paint, 3.6, LIP, 2.5,
                  G.mc.BAND_W, G.WORD_BAND_H, G.mc.CANVAS)


# The HUD face: Texturina at Grimoire's GRIMTEXT weight 680, display optical size 72, lining figures, thickened;
# stone cut in light relief, lit from the upper left, with grain and shallow pits.

FACE = ("CSHHEXEN", "CSHX")
SPACE = 16
KERNING = 0
INKS = ("CshHxGilt", "CshHxBlood")
FIGURES = "zero one two three four five six seven eight nine".split()


def carved(rng, a, ch):
    """Stone cut in light relief: beveled, lit from the upper left, grained and shallowly pitted, dimming a little
    to the foot."""
    h, w = a.shape
    y = np.clip(R.band_y(h), 0, 1)
    hgt = GR.blur(a, 1.2 * WR) / 255 * 6 + R.glyph_noise(rng, h, w, 3 * WR) * 0.30
    li, sp = GR.light(hgt, 1.0, 0.50)
    grain = 1 + R.glyph_noise(rng, h, w, 1.0 * WR) * 0.09
    pits = np.clip((R.glyph_noise(rng, h, w, 1.6 * WR, 2) - 0.42) * 4, 0, 1) * 0.16
    lum = 204 * li * grain * (1 - pits) * (1.05 - 0.13 * y) + 255 * sp * 0.55
    return np.clip(lum, 120, 255), a


def glyph(G, ch):
    font = R.face("Texturina.ttf", {"eight": 680, "ptical": 72}, {str(i): n + ".lf" for i, n in enumerate(FIGURES)})
    return R.glyph(FACE[1] + G.SUFFIX[ch], font, ch, 0.45, 2, carved)


def icon(G, fa, name, cp, fill, hot):
    """Champleve: enamel of the element's color in a raised cell of gilt bronze, a dark lip round it; hot, the enamel
    glows white towards its core, the bronze brightens, a halo of its color."""
    R.seed("hexen", name, "hot" if hot else "")
    K, n = fa.SS, fa.SIZE
    N = n * K
    sd = G.signed(fa.glyph_mask(cp), K)
    RW, OL = 2.0, 1.1
    c = np.array(fill, float)

    t = np.clip((sd + RW) / RW, 0, 1)
    ridge = np.sin(t * math.pi) * (sd <= 0) * (sd > -RW)
    dome = (1 - np.exp(-np.maximum(sd, 0) / 1.4)) * (sd > 0)
    hammer = GR.noise(N, N, 2.5 * K, 3) * 0.12 * K
    hgt = ridge * RW * K * 0.55 + (dome * 0.6 - 0.45) * K * (sd > 0) + hammer * (sd <= 0)
    li, sp = GR.light(hgt, 1.0, 0.38)

    tarnish = np.clip(0.82 + GR.noise(N, N, 6 * K, 3) * 0.3, 0.5, 1.2)
    bronze = GR.GOLD * (0.95 if hot else 0.74)
    rim = bronze[None, None] * (li * tarnish * (1.18 if hot else 1.0))[..., None] \
        + (sp * 120)[..., None] * np.array([1.0, 0.9, 0.7])

    mott = 1 + GR.noise(N, N, 3 * K, 3) * 0.07
    meniscus = 0.70 + 0.30 * np.clip(sd / 1.6, 0, 1)
    enamel = c[None, None] * (np.clip(0.86 + 0.34 * (li - 1), 0.55, 1.2) * mott * meniscus)[..., None]
    if hot:
        core = np.clip(sd / 2.6, 0, 1) * 0.78
        pale = c + (255 - c) * 0.66
        enamel = R.mix(enamel, pale[None, None] * mott[..., None], core)
    enamel += (sp * (200 if hot else 150))[..., None]

    lip = np.array([16, 10, 7.0])
    rgb = R.mix(R.mix(np.broadcast_to(lip, (N, N, 3)), rim, G.cover(sd, -RW, K)), enamel, G.cover(sd, 0, K))
    im = R.solid(rgb, G.cover(sd, -(RW + OL), K) * 255)
    if hot:
        im = R.glow_under(im, sd + RW + OL, c, 2.0, 0.55)
    im = im.resize((n, n), Image.LANCZOS)
    return GR.shadow(im, (1, 1), 1.0, 0.6)


def hit(G):
    """Four bone-silver daggers, points in, each cut as a V and crossed near its pommel; dark lip and shadow."""
    R.seed("hexen", "HITMARKR")
    k = R.HIT_K
    N = G.HIT * k
    R0, R1, RC = 5.6, 21.0, 17.2
    hgt = np.full((N, N), -9.0)
    for sx, sy, u, v in R.arms_frame(G.HIT, k):
        s = np.clip((u - R0) / (R1 - R0), 0, 1)
        hw = (0.22 + 0.95 * s ** 0.8) * np.clip((R1 + 0.2 - u) / 1.8, 0, 1)
        blade = np.where((u > R0 - 0.3) & (u < R1 + 0.2), hw - abs(v), -9)
        bar = np.where(abs(v) < 2.9, 0.62 - abs(u - RC), -9)
        hgt = np.maximum(hgt, np.maximum(blade, bar))
    m = np.clip(hgt * k + 0.5, 0, 1)
    li, sp = GR.light(np.clip(hgt, 0, None) * k * 0.95, 1.0, 0.34)
    bone = np.array([206, 196, 170.0])
    grain = 1 + GR.noise(N, N, 1.5 * k, 2) * 0.06
    rgb = bone[None, None] * (li * grain)[..., None] + (sp * 120)[..., None]
    lip = ndimage.grey_dilation(m, footprint=R.disc(1.0 * k))
    body = R.solid(R.mix(np.broadcast_to(np.array([18, 12, 8.0]), (N, N, 3)), rgb, m), lip * 255)
    body = body.resize((G.HIT, G.HIT), Image.LANCZOS)
    return GR.shadow(body, (1, 1), 0.8, 0.7)


RUNES = [
    # unit strokes on [-1, 1], drawn as incised lines
    [[(0, -1), (0, 1)], [(-0.75, -0.95), (0, -0.25), (0.75, -0.95)]],
    [[(-0.8, -0.8), (0.8, 0.8)], [(-0.8, 0.8), (0.8, -0.8)], [(-0.9, 0), (0.9, 0)]],
    [[(0, -1), (0.8, 0), (0, 1), (-0.8, 0), (0, -1)], [(0, -0.45), (0, 0.45)]],
    [[(-0.6, -1), (-0.6, 1)], [(-0.6, -0.9), (0.7, -0.2), (-0.6, 0.4)], [(0.1, 0.1), (0.8, 1)]],
]


def rune_mask(w, h, centers, rad, width, ss=4):
    im = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    for (cx, cy), strokes in zip(centers, RUNES):
        for st in strokes:
            pts = [((cx + x * rad) * ss, (cy + y * rad) * ss) for x, y in st]
            d.line(pts, fill=255, width=max(1, int(width * ss)), joint="curve")
            for x, y in (pts[0], pts[-1]):
                q = width * ss / 2
                d.ellipse([x - q, y - q, x + q, y + q], fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255


def crack(rng, w, h, x, y, ang, steps, step, width, ss=4):
    """A crack wandering from (x, y): an L image of its line."""
    im = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    pts = [(x * ss, y * ss)]
    for _ in range(steps):
        ang += (rng.random() - 0.5) * 1.1
        x, y = x + step * math.cos(ang), y + step * math.sin(ang)
        pts.append((x * ss, y * ss))
    d.line(pts, fill=255, width=max(1, int(width * ss)), joint="curve")
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255


def plate(G, name, w, h, ins, s):
    """Carved stone: a bead, a rolled molding, a gilt fillet and a cove, then a step down to a near-black field; at
    each corner a rough block, cracked and chipped, with an iron boss ringed by rivets and cut with a rune on the
    card."""
    rng = R.seed("hexen", name)
    P = lambda v: v * s  # noqa: E731
    e, dx, dy = R.edges(w, h)
    F = P(29)

    hgt = R.ridge(e, P(1), P(4.2)) * P(1.3)
    hgt += R.ridge(e, P(5), P(14.5)) ** 0.7 * P(3.6)
    hgt += (np.clip((e - P(15)) * 2, 0, 1) * np.clip((P(17.2) - e) * 2, 0, 1)) * P(2.0)
    cove = np.clip((e - P(17.2)) / P(6.8), 0, 1)
    hgt += np.where((e > P(17.2)) & (e < P(24)), P(2.2) - np.sin(cove * math.pi) * P(1.5), 0)
    hgt += np.where((e >= P(24)) & (e < F), P(2.2) - np.clip((e - P(25.5)) / P(3.5), 0, 1) * P(4.8), 0)
    hgt += np.where(e >= F, -P(2.6), 0)
    gilt = np.clip((e - P(15.2)) * 2, 0, 1) * np.clip((P(17.0) - e) * 2, 0, 1)

    grain = GR.noise(h, w, 3, 3) * 0.6 + GR.noise(h, w, 12, 3) * 0.9 + GR.noise(h, w, 40, 2) * 0.8
    hgt += grain * s * (e < F)

    # Corner blocks: rough-hewn, chamfered, a crack or two, the outer corner broken off.
    B = P(33)
    block = (dx < B) & (dy < B)
    rough = (GR.noise(h, w, 3, 3) * 0.8 + GR.noise(h, w, 10, 3) * 1.4) * s
    top = P(3.6) * np.clip((B - np.maximum(dx, dy)) / P(3.0), 0, 1) * np.clip(e / P(2.0), 0, 1) + rough
    cracks = np.zeros((h, w))
    for cx, cy in R.corner_centers(w, h, P(2)):
        a0 = math.atan2((h / 2 - cy), (w / 2 - cx)) + (rng.random() - 0.5) * 0.9
        cracks = np.maximum(cracks, crack(rng, w, h, cx, cy, a0, 6, P(4.5), max(0.8, P(1.1))))
    top -= cracks * P(2.4)
    cen = P(16.5)
    rb = np.hypot(dx - cen, dy - cen)
    RB = P(9.5)
    boss = (rb < RB + 0.5) & block
    hammer = GR.noise(h, w, 2, 2) * 0.35 * s
    domeh = P(3.4) + P(2.4) * np.sqrt(np.clip(1 - (rb / RB) ** 2, 0, 1)) + hammer
    seat = np.exp(-((rb - P(10.6)) / P(0.9)) ** 2) * P(1.4)
    rivets = np.zeros((h, w))
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        q = np.hypot(dx - (cen + P(12.6) * math.cos(a)), dy - (cen + P(12.6) * math.sin(a)))
        rivets = np.maximum(rivets, np.sqrt(np.clip(1 - (q / P(1.7)) ** 2, 0, 1)))
    rivets *= block
    blockh = np.where(boss, domeh, np.where(rivets > 0, np.maximum(top - seat, P(3.2) + rivets * P(2.4)), top - seat))
    if s >= 0.75:
        rune = rune_mask(w, h, R.corner_centers(w, h, cen), P(5.6), 1.7) * boss
    else:
        rune = ((np.minimum(abs(dx - cen), abs(dy - cen)) < 0.6) & (rb < RB * 0.62)).astype(float) * boss
    blockh -= rune * P(1.2)
    hgt = np.where(block, blockh, hgt)

    li, sp = GR.light(hgt, 1.0, 0.30)
    ao = R.occlusion(hgt, P(2.5))
    strata = np.clip(0.80 + GR.noise(h, w, 22, 3) * 0.34, 0.5, 1.2)
    stone = np.array([66, 64, 57.0])
    rgb = stone[None, None] * (li * strata * ao)[..., None] + (sp * 18)[..., None]
    moss = np.clip(GR.noise(h, w, 9, 3) * 2.2 - 0.6, 0, 1) * np.clip(1.4 - li, 0, 1)
    rgb = R.mix(rgb, np.array([34, 38, 26.0])[None, None] * li[..., None], moss * 0.5)
    blockstone = np.array([72, 69, 61.0])[None, None] * (li * ao * (0.86 + GR.noise(h, w, 8, 3) * 0.18))[..., None] \
        + (sp * 22)[..., None]
    rgb = np.where(block[..., None], blockstone, rgb)
    rgb *= (1 - cracks * 0.9 * block)[..., None]
    iron = GR.IRON[None, None] * 0.85 * (li * ao * (0.82 + GR.noise(h, w, 5, 3) * 0.24))[..., None] + (sp * 85)[..., None]
    rgb = np.where((boss | (rivets > 0.05))[..., None], R.mix(rgb, iron, np.maximum(boss, np.clip(rivets * 3, 0, 1))),
                   rgb)
    gold = GR.GOLD[None, None] * np.clip(li, 0.5, 1.4)[..., None] + (sp * 110)[..., None]
    rgb = R.mix(rgb, gold * 0.95, rune * 0.95)
    worn = np.clip(0.55 + GR.noise(h, w, 6, 3) * 0.7, 0, 1)
    rgb = R.mix(rgb, GR.GOLD[None, None] * 0.62 * np.clip(li, 0.6, 1.35)[..., None] + (sp * 60)[..., None],
                gilt * (~block) * worn * 0.85)
    rgb *= np.clip(0.4 + e / P(2.4), 0, 1)[..., None]

    field = np.array([14, 12, 11.0])
    shade = 0.32 + 0.68 * np.clip((e - F) / P(10), 0, 1)
    fk = np.clip((e - F) * 2, 0, 1) * (~block)
    rgb = R.mix(rgb, field[None, None] * shade[..., None], fk)
    alpha = np.where(fk > 0.5, 240.0, 255.0)
    broken = (dx + dy) - (P(4.5) + GR.noise(h, w, 2, 2) * P(2.0))
    alpha *= np.clip(broken + 0.5, 0, 1)
    im = R.solid(rgb, alpha)
    return G.nine_ready(im, ins, P(6))

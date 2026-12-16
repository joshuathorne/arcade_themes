"""CHARNEL, for BlooM, after the PDA's CHARNEL theme: gore. Callouts and comic words in Charnel's CHAHEAD capitals,
drawn with a pen from pda_themes' make_fonts.letters() plus "!" and "-", in gore paint darker towards the foot with a
lit edge and wear, runs dripping off stems and corners into blood, a dark outline and a shadow, "!!"; the HUD face
Voltaire, thickened, wet and worn, some stems running below the baseline; icons as wet tissue in a rim of clotted
blood; a hitmarker of four curved knife slashes; plates of an old brass pipe round a rusted steel lip, meat and a blood
gutter. Drawn from Voltaire (SIL OFL 1.1, fetch_fonts.py) with the helpers in _relief.py. Hooks:
joshs_arcade_doom/tools/theme_plugin.py.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _relief as R  # noqa: E402

GR = R.GR
CH = R.CH
WR = R.WR

WORDS = {"csh_knife": "SKEWERED!", "csh_thrown": "TNT!"}
BANGS = 2


# Callouts and comic words: Charnel's CHAHEAD capitals and gore.

PEN = 1.75            # of a letter's 10; Charnel's headings use 1.5
GAP = 1.0             # between letters, in a letter's units
SPACE_U = 3.0
DRIP = 3.2            # longest run below the baseline, in a letter's units
# Letters whose foot is a curve; a run under a curve reads as a cedilla.
ROUND_FOOT = set("!CGJOQSU")
FOOT = 9.3            # a stroke point at or below this line can run
BANG = (1.4, [[(.7, 0), (.7, 6.7)], [(.7, 8.5), (.7, 10)]])
# A bar on the letters' bar line, no foot, so it never runs.
HYPHEN = (3.6, [[(.6, 5.9), (3.0, 5.9)]])
# The free end of these letters' foot bar sits just above FOOT: a run off a bar's tip reads as an ogonek,
# so they run from the stem or the corner only. The pen still squares the foot off flat on the baseline.
BAR_TIP = ("ELZ", 9.25)


def charnel():
    """Charnel's letters() with "!", "-" and the BAR_TIP feet."""
    q = R.letters()
    for c in BAR_TIP[0]:
        w, lines = q[c]
        q[c] = (w, [lines[0][:-1] + [(lines[0][-1][0], BAR_TIP[1])]] + lines[1:])
    q["!"] = BANG
    q["-"] = HYPHEN
    return q


def mask(text, rng):
    q = charnel()
    k = 24                                  # hi-res pixels to a letter's unit
    top = 1.0                               # room over the top line
    width = sum(SPACE_U if c == " " else q[c][0] + GAP for c in text) - GAP + 1.2
    im = Image.new("L", (int(width * k), int((top + 10 + DRIP + 1.5) * k)), 0)
    d = ImageDraw.Draw(im)
    pen = int(PEN * k)
    at = lambda x, p: ((x + p[0] + 0.6) * k, (p[1] + top) * k)  # noqa: E731

    x, feet = 0.0, []
    for c in text:
        if c == " ":
            x += SPACE_U
            continue
        w, lines = q[c]
        for ln in lines:
            pts = [at(x, p) for p in ln]
            d.line(pts, fill=255, width=pen, joint="curve")
            # Strokes that reach the baseline can run.
            if c not in ROUND_FOOT:
                feet += [px for (px, py) in pts if py >= (top + FOOT) * k]
        x += w + GAP

    # A letter stops square at its lines.
    d.rectangle([0, 0, im.width, top * k - 1], fill=0)
    d.rectangle([0, (top + 10) * k, im.width, im.height], fill=0)

    # Runs off the baseline: one or two words' worth of feet bleed.
    feet = sorted(set(int(f) for f in feet))
    base_y = (top + 10) * k
    for f in feet:
        if rng.random() < 0.45:
            continue
        ln = (0.8 + (DRIP - 1.1) * rng.random() ** 1.4) * k
        wide = pen * (0.32 + 0.22 * rng.random())
        cx = f + (rng.random() - 0.5) * pen * 0.5
        d.polygon([(cx - pen * 0.5, base_y - 2), (cx - wide / 2, base_y + ln),
                   (cx + wide / 2, base_y + ln), (cx + pen * 0.5, base_y - 2)], fill=255)
        bulb = wide * 0.62
        d.ellipse([cx - bulb, base_y + ln - bulb * 1.1, cx + bulb, base_y + ln + bulb * 1.1], fill=255)

    bb = im.getbbox()
    crop = im.crop(bb)
    # The lines as fractions of the crop's height: the paint darkens down to the baseline, and the runs below it.
    h = bb[3] - bb[1]
    return crop, ((top * k - bb[1]) / h, (base_y - bb[1]) / h)


def paint(rng, a, col, lines):
    """Gore in the state's color: darker towards the foot, a lit edge, wear; runs go dark and wet."""
    h, w = a.shape
    t0, t1 = lines
    y = (np.arange(h)[:, None] / h - t0) / (t1 - t0)
    li, sp = GR.light(GR.blur(a, 1.0 * WR) / 255 * 6 + R.word_noise(rng, h, w, 2 * WR, 2) * 0.3, 1.0, 0.5)
    worn = 0.92 + R.word_noise(rng, h, w, 1.6 * WR, 3) * 0.22
    c = np.array(col, float)
    shade = 1.10 - 0.40 * np.clip(y, 0, 1)
    rgb = c[None, None] * (shade * np.clip(li * worn, 0.40, 1.25))[..., None]
    rgb += (c * 0.3 + 170)[None, None] * (np.clip(li - 1.06, 0, 1) * 0.8 + sp * 0.35)[..., None]
    # Below the baseline the color runs into blood.
    run = np.clip((y - 1.0) / 0.25, 0, 1)
    blood = np.array([120, 6, 4.0])
    rgb = rgb * (1 - run * 0.75)[..., None] + (blood * np.clip(li, 0.5, 1.3)[..., None]) * (run * 0.75)[..., None]
    return rgb


LIP = (14, 2, 2)


def callout(G, name, word, col):
    return R.word("bloom/" + name, word, col, mask, paint, 2.2, LIP, 1.5, G.BAND_W, G.BAND_H, G.CANVAS)


def comic(G, text, fill, name):
    m = R.condensed(mask, G.mc.BAND_W, G.WORD_BAND_H)
    return R.word("bloom/comic/" + name, R.bangs(text, BANGS), fill, m, paint, 3.4, LIP, 2.5,
                  G.mc.BAND_W, G.WORD_BAND_H, G.mc.CANVAS)


# The HUD face: Voltaire, thickened, tabular figures, whose 1 has a flag and a foot and never reads as I; wet and
# worn: chipped edge, lit edge, glints, streaks, darker to the foot; stems of RUNS drip below the baseline; figures
# stay clean.

FACE = ("CSHBLOOM", "CSHB")
SPACE = 14
KERNING = 0
INKS = ("CshBlBile", "CshBlGore")
FIGURES = "zero one two three four five six seven eight nine".split()

# Letters that stand on a vertical stem; a run under a bar or a diagonal reads as an accent.
RUNS = set("BDEFHIKLMNPRT")
STEM = 12             # final rows a stem must fill above the baseline


def worn(rng, a, ch):
    """Wet and worn: chipped edges, a lit edge and glints, vertical streaks, darker to the foot. Some stems run a
    short way below the baseline; figures stay clean."""
    h, w = a.shape
    edge = GR.blur(a, 0.8 * WR) / 255
    # Chips out of the edge only: the stroke's middle stays whole.
    chips = np.clip((R.glyph_noise(rng, h, w, 1.4 * WR, 2) - 0.30) * 3, 0, 1)
    a = a * (1 - chips * np.clip((0.72 - edge) * 3, 0, 1) * 0.9)

    if ch in RUNS:
        stem = a[(R.BASE - STEM) * WR:(R.BASE - 1) * WR].min(0) > 200
        im = Image.fromarray(a.astype(np.uint8))
        d = ImageDraw.Draw(im)
        xs = np.where(stem)[0]
        for r in (np.split(xs, np.where(np.diff(xs) > 1)[0] + 1) if len(xs) else []):
            if len(r) < 3 * WR or rng.random() < 0.45:
                continue
            cx = (r[0] + r[-1]) / 2 + (rng.random() - 0.5) * len(r) * 0.3
            ln = (2.0 + 2.5 * rng.random()) * WR
            wide = min(len(r) * 0.45, (1.0 + 0.6 * rng.random()) * WR)
            y0 = R.BASE * WR - 2
            d.polygon([(r[0], y0), (cx - wide / 2, y0 + ln), (cx + wide / 2, y0 + ln), (r[-1], y0)], fill=255)
            d.ellipse([cx - wide * 0.6, y0 + ln - wide * 0.7, cx + wide * 0.6, y0 + ln + wide * 0.7], fill=255)
        a = np.asarray(im).astype(float)

    y = R.band_y(h)
    li, sp = GR.light(GR.blur(a, 0.9 * WR) / 255 * 6 + R.glyph_noise(rng, h, w, 2 * WR, 2) * 0.3, 1.0, 0.52)
    streak = 1 + R.glyph_noise(rng, h, w, 1.2 * WR, 2, stretch=6) * 0.10
    wear = 1 + R.glyph_noise(rng, h, w, 1.6 * WR) * 0.08
    shade = 1.06 - 0.26 * np.clip(y, 0, 1)
    lum = 206 * shade * np.clip(li * wear * streak, 0.55, 1.25) + 255 * sp * 0.6
    # Below the baseline the run darkens.
    lum *= 1 - 0.30 * np.clip((y - 1.0) * 6, 0, 1)
    return np.clip(lum, 120, 255), a


def glyph(G, ch):
    font = R.face("Voltaire-Regular.ttf", None, {str(i): n + ".tf" for i, n in enumerate(FIGURES)})
    return R.glyph(FACE[1] + G.SUFFIX[ch], font, ch, 0.55, 2, worn)


def drips(rng, solid_mask, k, count, lo, hi, bottom_limit):
    """Runs hanging off the lowest points of a mask: a tapering polygon and a bulb, hi-res L image."""
    H, W = solid_mask.shape
    rows = np.where(solid_mask.any(0), H - 1 - np.argmax(solid_mask[::-1], 0), -1)
    win = int(4 * k)
    cand = [x for x in range(win, W - win)
            if rows[x] > H * 0.5 and rows[x] == rows[x - win:x + win + 1].max()]
    picks = []
    for x in rng.permutation(cand):
        if all(abs(x - p) > 9 * k for p in picks):
            picks.append(int(x))
        if len(picks) == count:
            break
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for x in picks:
        y = rows[x]
        ln = min((lo + (hi - lo) * rng.random()) * k, bottom_limit - y - 1.5 * k)
        if ln < 1.2 * k:
            continue
        w = (0.55 + 0.3 * rng.random()) * k
        d.polygon([(x - w * 1.5, y - k), (x - w * 0.55, y + ln), (x + w * 0.55, y + ln), (x + w * 1.5, y - k)], fill=255)
        b = w * 0.95
        d.ellipse([x - b, y + ln - b * 1.2, x + b, y + ln + b * 1.0], fill=255)
    return np.asarray(im).astype(float) / 255


def icon(G, fa, name, cp, fill, hot):
    """The glyph as wet tissue of the element's color, veined, in a rim of clotted blood that runs; hot, a pale core,
    a fresh blood rim and a halo of its color."""
    rng = R.seed("bloom", name, "hot" if hot else "")
    K, n = fa.SS, fa.SIZE
    N = n * K
    sd = G.signed(fa.glyph_mask(cp), K)
    OL = 3.0
    c = np.array(fill, float)

    meat = CH.meat(N, N)
    fib = meat.mean(-1)
    fib = np.clip(fib / max(1e-3, fib[sd > 0].mean()), 0.45, 1.7)

    glyph_k = G.cover(sd, 0, K)
    # The rim sags: thicker where its edge faces down.
    gy, gx = np.gradient(sd)
    down = np.clip(-gy / np.maximum(np.hypot(gx, gy), 1e-6), 0, 1) ** 1.5
    rim = OL + 1.1 * down
    outer = G.cover(sd + rim - OL, -OL, K)
    run = drips(rng, sd + rim - OL > -OL, K, 3, 2.0, 5.0, N - 1.5 * K)

    plump = np.sqrt(np.clip(sd / 2.4, 0, 1))
    bead = GR.blur(np.maximum(outer, run) * 255, 1.1 * K) / 255
    hgt = plump * 1.8 * K + (fib - 1) * 0.35 * K * glyph_k + bead * 1.6 * K * (1 - glyph_k)
    li, sp = GR.light(hgt, 1.0, 0.30)

    vein = np.exp(-(GR.noise(N, N, 9 * K, 3) / 0.035) ** 2) * glyph_k
    lum = (0.50 + 0.50 * fib) * np.clip(li, 0.45, 1.35)
    tissue = c[None, None] * lum[..., None]
    tissue = R.mix(tissue, c[None, None] * 0.28 + np.array([40, 0, 4.0]), vein * 0.55)
    if hot:
        core = np.clip(sd / 2.2, 0, 1) * 0.7
        pale = c + (255 - c) * 0.62
        tissue = R.mix(tissue, pale[None, None] * np.clip(li, 0.7, 1.3)[..., None], core)
    tissue += (sp * (230 if hot else 170))[..., None] * np.array([1.0, 0.86, 0.84])

    gore = np.array([165, 12, 8.0]) if hot else np.array([70, 4, 3.0])
    blood = gore[None, None] * np.clip(li, 0.4, 1.5)[..., None] \
        + (sp * 150)[..., None] * np.array([1.0, 0.72, 0.68])
    blood = R.mix(blood, np.array([22, 1, 1.0]), np.clip(-sd - rim + 1.2, 0, 1) * (run < 0.5) * 0.6)

    rgb = R.mix(blood, tissue, glyph_k)
    alpha = np.maximum(outer, run)
    im = R.solid(rgb, alpha * 255)
    if hot:
        im = R.glow_under(im, sd + rim, c, 2.0, 0.5)
    im = im.resize((n, n), Image.LANCZOS)
    return GR.shadow(im, (1, 1), 1.0, 0.55)


def hit(G):
    """Four curved knife slashes of wet blood, points in, drops flung off their outer ends; dark lip and shadow."""
    rng = R.seed("bloom", "HITMARKR")
    k = R.HIT_K
    N = G.HIT * k
    R0, R1 = 5.8, 21.5
    shape = np.zeros((N, N))
    hgt = np.zeros((N, N))
    for sx, sy, u, v in R.arms_frame(G.HIT, k):
        s = np.clip((u - R0) / (R1 - R0), 0, 1)
        bend = 1.9 * s ** 2
        hw = 2.1 * s ** 0.5 * (1 - s) ** 0.3
        d = hw - abs(v - bend)
        inside = (u > R0) & (u < R1)
        shape = np.maximum(shape, np.where(inside, np.clip(d * k + 0.5, 0, 1), 0))
        hgt = np.maximum(hgt, np.where(inside, np.clip(d, 0, None), 0))
    drops = Image.new("L", (N, N), 0)
    dd = ImageDraw.Draw(drops)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for _ in range(3):
            r = R1 - 2.5 + rng.random() * 4.0
            side = 2.6 + rng.random() * 2.2
            ang = math.atan2(sy, sx) + (side / r) * (1 if rng.random() < 0.5 else -1)
            x, y = G.HIT / 2 + r * math.cos(ang), G.HIT / 2 + r * math.sin(ang)
            q = 0.45 + rng.random() * 0.45
            if 1.5 < x < G.HIT - 1.5 and 1.5 < y < G.HIT - 1.5:
                dd.ellipse([(x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k], fill=255)
    dm = np.asarray(drops).astype(float) / 255
    shape = np.maximum(shape, dm)
    hgt = hgt + GR.blur(dm * 255, 0.4 * k) / 255 * 0.5
    li, sp = GR.light(hgt * k * 0.9, 1.0, 0.30)
    thick = np.clip(hgt / 1.2, 0, 1)
    gore = np.array([176, 14, 9.0]) * (1 - thick)[..., None] + np.array([104, 3, 4.0]) * thick[..., None]
    rgb = gore * np.clip(li, 0.4, 1.4)[..., None] + (sp * 210)[..., None] * np.array([1.0, 0.74, 0.7])
    lip = ndimage.grey_dilation(shape, footprint=R.disc(0.75 * k))
    body = R.solid(R.mix(np.broadcast_to(np.array([24, 2, 2.0]), (N, N, 3)), rgb, shape), lip * 255)
    body = body.resize((G.HIT, G.HIT), Image.LANCZOS)
    return GR.shadow(body, (1, 1), 0.8, 0.7)


def plate(G, name, w, h, ins, s):
    """An old brass pipe round a rusted steel lip, a band of muscle with its sinew, a gutter of blood, a dried-blood
    field; at the corners the pipe bends through couplings and the meat has swollen over it, rotting, a bone through
    it, blood thrown about."""
    rng = R.seed("bloom", name)
    P = lambda v: v * s  # noqa: E731
    e, dx, dy = R.edges(w, h, P(15))
    FLD = P(35.5)

    lipk = np.clip((P(3.5) - e) * 1.5, 0, 1)
    lip_h = P(1.4) * np.clip(e / P(1.2), 0, 1)
    pc, pr = P(9.5), P(6)
    pipe_k = np.clip((pr - abs(e - pc)) * 1.5, 0, 1)
    pipe_h = R.ridge(e, pc - pr, pc + pr) * pr * 0.95

    coup = np.zeros((h, w))
    bolt = np.zeros((h, w))
    for along, across in ((dx, dy), (dy, dx)):
        on = (abs(along - P(29)) < P(3)) & (abs(across - pc) < pr + P(1.4)) & (across < P(20))
        coup = np.maximum(coup, on * np.sqrt(np.clip(1 - ((across - pc) / (pr + P(1.4))) ** 2, 0, 1)))
        bolt = np.maximum(bolt, np.clip(1 - np.hypot(along - P(29), across - pc) / P(1.6), 0, 1))
    pipe_h = np.maximum(pipe_h, coup * (pr + P(1.4)) * 0.95) + bolt * P(1.2)
    pipe_k = np.maximum(pipe_k, (coup > 0) * 1.0)

    # Muscle: fibers along the band, a pale sinew on its outer side.
    m0, m1 = P(17.5), P(31)
    meat_k = np.clip((e - m0) * 1.2, 0, 1) * np.clip((m1 - e) * 1.2, 0, 1)
    fib_n = GR.noise(h, w, 2, 2)
    fiber = np.sin(e / P(0.8) * math.pi + fib_n * 3.0) * 0.5 + 0.5
    # Three bundles with dark crevices between.
    b1, b2 = m0 + (m1 - m0) / 3, m0 + 2 * (m1 - m0) / 3
    bundles = R.ridge(e, m0, b1) ** 0.7 * P(2.6) + R.ridge(e, b1, b2) ** 0.7 * P(3.2) \
        + R.ridge(e, b2, m1) ** 0.7 * P(2.3)
    crevice = np.exp(-((e - b1) / P(0.7)) ** 2) + np.exp(-((e - b2) / P(0.7)) ** 2)
    meat_h = bundles + fiber * P(0.35) + GR.noise(h, w, 6, 3) * P(0.6)
    sinew = np.exp(-((e - P(19.4)) / P(0.9)) ** 2)
    meat_tex = CH.meat(h, w)

    # Overgrowth at the corners.
    cz = (dx < P(34)) & (dy < P(34))
    wob = GR.noise(h, w, 5, 2)
    lr = np.hypot(dx - P(19), dy - P(19)) / P(14.5 + 3.5 * wob)
    lump = np.clip(1 - lr, 0, 1) * cz
    over_k = np.clip(lump * 3 - 0.15, 0, 1)
    meat_h = np.where(over_k > 0, np.maximum(meat_h * (1 - over_k), lump ** 0.5 * P(7.5) + GR.noise(h, w, 3, 3) * P(0.9)),
                      meat_h)
    meat_k = np.maximum(meat_k, over_k)

    # A splinter of bone through the swelling.
    bone = np.zeros((h, w))
    if s >= 0.75:
        for qx, qy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            if rng.random() < 0.5:
                continue
            ax, ay = (dx - P(20)), (dy - P(20))
            a = math.radians(30 + 30 * rng.random())
            u = ax * math.cos(a) + ay * math.sin(a)
            v = -ax * math.sin(a) + ay * math.cos(a)
            sel = ((np.arange(w)[None, :] < w / 2) == (qx > 0)) & ((np.arange(h)[:, None] < h / 2) == (qy > 0))
            bone = np.maximum(bone, sel * np.sqrt(np.clip(1 - (u / P(9)) ** 2 - (v / P(1.8)) ** 2, 0, 1)))
    meat_h = np.maximum(meat_h, bone * P(8.5))

    gut_k = np.clip((e - P(30.5)) * 1.2, 0, 1) * np.clip((FLD - e) * 1.2, 0, 1)
    gut_h = -P(1.6) + R.ridge(e, P(30.5), FLD) * P(0.6)

    hgt = lip_h * lipk + pipe_h * pipe_k * (1 - meat_k) + meat_h * meat_k + gut_h * gut_k \
        - P(1.2) * (1 - lipk) * (1 - pipe_k) * (1 - meat_k) * (1 - gut_k) * (e < FLD)
    hgt += GR.noise(h, w, 3, 3) * 0.25 * s
    li, sp = GR.light(hgt, 1.0, 0.28)
    ao = R.occlusion(hgt, P(2.5))

    steel = CH.steel(h, w) * 0.85 * np.clip(li * ao, 0.4, 1.5)[..., None]
    steel = R.mix(steel, np.array([78, 36, 18.0])[None, None] * np.clip(li, 0.5, 1.3)[..., None],
                  np.clip(GR.noise(h, w, 8, 3) * 2 - 0.2, 0, 1) * 0.7)
    grime = np.clip(0.72 + CH.streaks(h, w, 9, 30) * 0.35, 0.4, 1.1)
    brass = np.array([108, 86, 56.0])
    rustk = np.clip(GR.noise(h, w, 14, 4) * 1.8 - 0.25, 0, 1)
    pipe = brass[None, None] * (li * grime * ao)[..., None] + (sp * 70)[..., None] * np.array([1.0, 0.92, 0.8])
    pipe = R.mix(pipe, np.array([70, 36, 20.0])[None, None] * np.clip(li, 0.4, 1.3)[..., None], rustk * 0.75)
    pipe = R.mix(pipe, np.array([150, 140, 120.0])[None, None] * np.clip(li, 0.4, 1.4)[..., None], bolt)

    lo, hi_ = np.array([44, 7, 6.0]), np.array([116, 36, 26.0])
    tone = np.clip(0.2 + 0.6 * fiber * (0.7 + 0.5 * GR.noise(h, w, 8, 3)) + GR.noise(h, w, 30, 3) * 0.25, 0, 1)
    tone *= 1 - np.clip(crevice, 0, 1) * 0.8
    muscle = (lo[None, None] * (1 - tone)[..., None] + hi_[None, None] * tone[..., None])
    muscle = R.mix(muscle, meat_tex * 1.1, over_k * 0.85)
    muscle = R.mix(muscle, np.array([150, 124, 96.0])[None, None], sinew * 0.6 * (1 - over_k))
    meat = muscle * np.clip(li * ao, 0.35, 1.4)[..., None] + (sp * 55)[..., None] * np.array([1.0, 0.86, 0.8])
    rot = np.clip(GR.noise(h, w, 6, 3) * 2.8 - 0.7, 0, 1) * over_k
    meat = R.mix(meat, np.array([38, 34, 14.0])[None, None] * np.clip(li, 0.5, 1.3)[..., None], rot * 0.85)
    bonec = CH.BONE[None, None] * 1.15 * np.clip(li, 0.4, 1.5)[..., None] + (sp * 60)[..., None]
    meat = R.mix(meat, bonec, np.clip(bone * 4, 0, 1))
    gutter = np.array([44, 2, 2.0])[None, None] * np.clip(li, 0.5, 1.4)[..., None] \
        + (sp * 70)[..., None] * np.array([1.0, 0.72, 0.68])
    dark = np.array([8, 3, 3.0])

    rgb = np.broadcast_to(dark, (h, w, 3)).copy()
    rgb = R.mix(rgb, steel, lipk)
    rgb = R.mix(rgb, pipe, pipe_k)
    rgb = R.mix(rgb, meat, meat_k)
    rgb = R.mix(rgb, gutter, gut_k)

    # Blood thrown about the corners, and runs off the swelling.
    sp_m = Image.new("L", (w * 4, h * 4), 0)
    sd_ = ImageDraw.Draw(sp_m)
    for cx, cy in R.corner_centers(w, h, P(18)):
        for _ in range(int(16 * s) + 4):
            a = rng.random() * 2 * math.pi
            r = P(6) + rng.random() ** 1.5 * P(15)
            q = (0.4 + rng.random() ** 2 * 1.8) * max(0.6, s)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            sd_.ellipse([(x - q) * 4, (y - q) * 4, (x + q) * 4, (y + q) * 4], fill=255)
        if cy < h / 2 and s >= 0.75:
            for _ in range(2):
                x = cx + (rng.random() - 0.5) * P(12)
                ln = P(8) + rng.random() * P(8)
                q = P(0.9) + rng.random() * P(0.6)
                y0 = cy + P(4)
                sd_.polygon([((x - q * 1.6) * 4, y0 * 4), ((x - q * 0.6) * 4, (y0 + ln) * 4),
                             ((x + q * 0.6) * 4, (y0 + ln) * 4), ((x + q * 1.6) * 4, y0 * 4)], fill=255)
                sd_.ellipse([(x - q) * 4, (y0 + ln - q) * 4, (x + q) * 4, (y0 + ln + q * 1.2) * 4], fill=255)
    spat = np.asarray(sp_m.resize((w, h), Image.LANCZOS)).astype(float) / 255 * cz
    rgb = R.mix(rgb, np.array([96, 5, 4.0])[None, None] * np.clip(li, 0.6, 1.3)[..., None] + (sp * 60)[..., None],
                spat * 0.92)

    field = np.array([18, 5, 4.0])
    shade = 0.38 + 0.62 * np.clip((e - FLD) / P(4.5), 0, 1)
    fk = np.clip((e - FLD) * 2, 0, 1) * (1 - np.maximum(meat_k, spat) * cz)
    rgb = R.mix(rgb, field[None, None] * shade[..., None], fk)
    rgb *= np.clip(0.5 + e / P(2.5), 0, 1)[..., None]
    alpha = np.where(fk > 0.5, 242.0, 255.0)
    rr = np.hypot(np.maximum(0, P(2.5) - dx), np.maximum(0, P(2.5) - dy))
    alpha *= np.clip(P(2.5) - rr + 0.5, 0, 1)
    im = R.solid(rgb, alpha)
    return G.nine_ready(im, ins, P(6))

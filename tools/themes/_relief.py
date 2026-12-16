"""Drawing shared by the GRIMOIRE and CHARNEL renderers (hexen.py, bloom.py): lit relief after the PDA themes of those
names, with helpers from ../../../pda_themes/tools (make_grimoire: blur, light, noise, solid, shadow; make_charnel:
meat, steel, streaks; make_fonts: letters), which this module only reads and writes no bytecode beside.

Words: a mask painted in relief, ringed, shadowed and fitted to a band. Glyphs: a face cut onto the 65-pixel band,
painted, then brought down to final pixels with its luminance weighted by coverage. Icons, the hitmarker and plates:
height fields lit from the upper left. Each image draws from a generator seeded by its set and name, so a rerun writes
the same pixels. Not a renderer: theme_plugin.py skips files that start with "_".
"""
import io
import math
import os
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

FONTS = os.environ.get("ARCADE_THEMES_FONTS", "E:/tmp/grim/fonts")
PDA_THEMES = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                                           "pda_themes", "tools"))

sys.dont_write_bytecode = True
if PDA_THEMES not in sys.path:
    sys.path.insert(0, PDA_THEMES)
import make_grimoire as GR  # noqa: E402
import make_charnel as CH  # noqa: E402
from make_fonts import letters  # noqa: E402

WR = 4                # work resolution, pixels per final pixel


# Words

def word_noise(rng, h, w, cell, octaves=4, gain=0.55):
    """make_grimoire.noise on a generator of its own, so each word's grain is fixed by its name."""
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        gh, gw = max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)
        g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
        out += (np.asarray(g.resize((w, h), Image.BICUBIC)).astype(float) / 127.5 - 1) * amp
        tot += amp
        amp *= gain
        cell = max(1.5, cell / 2)
    return out / tot


def word_dilate(a, r):
    """The mask grown by a disc of radius r pixels; its edge keeps the mask's anti-aliasing."""
    out = a.copy()
    ri = int(np.ceil(r))
    for dy in range(-ri, ri + 1):
        for dx in range(-ri, ri + 1):
            if dx * dx + dy * dy <= r * r + 0.5:
                out = np.maximum(out, np.roll(np.roll(a, dy, 0), dx, 1))
    return out


def rgba(rgb, alpha):
    a = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)])
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def bangs(text, n, lower=False):
    """The word with its "!" run set to `n`; a word without "!" stays without."""
    w = text.rstrip("!")
    if lower:
        w = w.lower()
    return w + "!" * n if text.endswith("!") else w


# Comic words are narrowed to at most this much of their width when too long for the band's shape.
CONDENSE = 0.85


def condensed(maskf, band_w, band_h):
    """`maskf` with its word narrowed, at most to CONDENSE, towards the band's shape."""
    def mask(text, rng):
        im, lines = maskf(text, rng)
        sx = max(CONDENSE, min(1.0, band_w / band_h * im.height / im.width))
        return im.resize((max(1, round(im.width * sx)), im.height), Image.LANCZOS), lines
    return mask


def word(key, text, col, maskf, paint, ring_px, ring_col, sh, band_w, band_h, canvas):
    """The word `maskf(text, rng)` painted by `paint(rng, a, col, lines)`, ringed in `ring_col` `ring_px` final pixels
    out, shadowed `sh` pixels down and right, fitted to the band and centered on (canvas/2, 100). `key` seeds the
    generator."""
    rng = np.random.default_rng(zlib.crc32(key.encode()))
    hi, lines = maskf(text, rng)

    # Fit the word and its outline and its shadow's blur into the band.
    room = 2 * ring_px + sh + 2
    s = min((band_w - room) / hi.width, (band_h - room) / hi.height)
    fw, fh = max(1, int(round(hi.width * s))), max(1, int(round(hi.height * s)))
    pad = int(np.ceil(ring_px + sh + 3))
    W, H = (fw + 2 * pad) * WR, (fh + 2 * pad) * WR
    m = Image.new("L", (W, H), 0)
    m.paste(hi.resize((fw * WR, fh * WR), Image.LANCZOS), (pad * WR, pad * WR))
    a = np.asarray(m).astype(float)

    # Lines as fractions of the work canvas.
    if lines:
        lines = tuple((pad * WR + f * fh * WR) / H for f in lines)
    body = rgba(paint(rng, a, col, lines), a)

    ring = word_dilate(a, ring_px * WR)
    shadow = np.roll(np.roll(ring, int(sh * WR), 0), int(sh * WR), 1)
    shadow = GR.blur(shadow, 1.2 * WR) * 0.8

    out = rgba(np.zeros((H, W, 3)), shadow)
    out.alpha_composite(rgba(np.broadcast_to(np.array(ring_col, float), (H, W, 3)), ring))
    out.alpha_composite(body)
    out = out.resize((W // WR, H // WR), Image.LANCZOS)

    crop = out.crop(out.getbbox())
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    img.paste(crop, ((canvas - crop.width) // 2, 100 - crop.height // 2), crop)
    return img


# Glyphs

TALL = 65             # glyph height, as the arcade's CSHARCADE
TOP = 1               # cap top row
BASE = 58             # first row under the baseline


def glyph_noise(rng, h, w, cell, octaves=3, gain=0.55, stretch=1.0):
    """Value noise in -1..1 on the glyph's own generator; `stretch` draws it out vertically."""
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        gh, gw = max(2, int(h / (cell * stretch)) + 2), max(2, int(w / cell) + 2)
        g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
        out += (np.asarray(g.resize((w, h), Image.BICUBIC)).astype(float) / 127.5 - 1) * amp
        tot += amp
        amp *= gain
        cell = max(1.5, cell / 2)
    return out / tot


def glyph_dilate(a, r):
    """The mask grown by a disc of radius r pixels; ink at one edge never wraps round to the other."""
    ri = int(np.ceil(r))
    a = np.pad(a, ri)
    out = a.copy()
    for dy in range(-ri, ri + 1):
        for dx in range(-ri, ri + 1):
            if dx * dx + dy * dy <= r * r + 0.5:
                out = np.maximum(out, np.roll(np.roll(a, dy, 0), dx, 1))
    return out[ri:-ri, ri:-ri]


_faces = {}


def face(path, axes, glyphs):
    """The face with `glyphs` (char -> glyph name) in its cmap, at a size whose H is the cap height; loaded once."""
    if path in _faces:
        return _faces[path]
    data = open(os.path.join(FONTS, path), "rb").read()
    if glyphs:
        from fontTools.ttLib import TTFont
        f = TTFont(io.BytesIO(data))
        order = set(f.getGlyphOrder())
        for table in f["cmap"].tables:
            for ch, g in glyphs.items():
                if ord(ch) in table.cmap and g in order:
                    table.cmap[ord(ch)] = g
        buf = io.BytesIO()
        f.save(buf)
        data = buf.getvalue()

    def at(size):
        font = ImageFont.truetype(io.BytesIO(data), size)
        if axes:
            names = [a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
                     for a in font.get_variation_axes()]
            font.set_variation_by_axes([next((v for k, v in axes.items() if k in n), None) or a["default"]
                                        for n, a in zip(names, font.get_variation_axes())])
        return font

    probe = 400
    cap = -at(probe).getbbox("H", anchor="ls")[1]
    _faces[path] = at(int(round(probe * (BASE - TOP) * WR / cap)))
    return _faces[path]


def glyph_mask(font, ch, grow, pad):
    """The character on the band at work resolution, cropped to its ink plus `pad` final pixels a side."""
    size = font.size
    im = Image.new("L", (size * 3, TALL * WR), 0)
    ImageDraw.Draw(im).text((size, BASE * WR), ch, font=font, fill=255, anchor="ls")
    a = np.asarray(im).astype(float)
    if grow:
        a = glyph_dilate(a, grow * WR)
    cols = np.where(a.max(0) > 0)[0]
    a = a[:, cols[0]:cols[-1] + 1]
    w = int(np.ceil(a.shape[1] / WR)) + 2 * pad
    out = np.zeros((TALL * WR, w * WR))
    x = (out.shape[1] - a.shape[1]) // 2
    out[:, x:x + a.shape[1]] = a
    return out


def band_y(h):
    """0 at the cap top, 1 on the baseline, per work row."""
    return ((np.arange(h)[:, None] / WR) - TOP) / (BASE - TOP)


def glyph(lump, font, ch, grow, pad, paint):
    """(L, A) of `ch`: its mask grown by `grow` and padded by `pad` final pixels, painted by `paint(rng, a, ch)`,
    and brought down to final pixels with the luminance weighted by coverage, so edges keep their face's light.
    `lump` seeds the generator."""
    rng = np.random.default_rng(zlib.crc32(lump.encode()))
    a = glyph_mask(font, ch, grow, pad)
    lum, a = paint(rng, a, ch)
    a = np.clip(a, 0, 255)
    size = (a.shape[1] // WR, TALL)
    A = np.asarray(Image.fromarray(a.astype(np.float32), "F").resize(size, Image.LANCZOS))
    LA = np.asarray(Image.fromarray((lum * a / 255).astype(np.float32), "F").resize(size, Image.LANCZOS))
    A = np.clip(A, 0, 255)
    L = np.where(A > 0.5, np.clip(LA * 255 / np.maximum(A, 0.5), 120, 255), 0)
    A = np.where(A < 1, 0, A)
    return L, A


# Icons, hitmarker and plates

HIT_K = 8             # hitmarker supersample


def seed(*tag):
    """Reseeds the generator make_grimoire.noise (and make_charnel through it) draws from."""
    GR.rng = np.random.default_rng(zlib.crc32("/".join(tag).encode()))
    return GR.rng


def solid(rgb, a):
    return GR.solid(rgb, a)


def mix(a, b, k):
    k = np.clip(k, 0, 1)[..., None]
    return a * (1 - k) + b * k


def glow_under(im, sd_px, col, reach, strength):
    """A halo of col outside the shape, fading over reach pixels; drawn under im."""
    beyond = np.maximum(0.0, -sd_px)
    a = np.exp(-beyond / reach) * strength * 255
    halo = solid(np.broadcast_to(np.array(col, float), sd_px.shape + (3,)), a)
    halo.alpha_composite(im)
    return halo


def arms_frame(hit, k):
    """Per-pixel (along, across) coordinates of the four diagonal arms of a `hit`-pixel hitmarker, final pixels, at
    supersample k."""
    N = hit * k
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / k
    px, py = xx - hit / 2, yy - hit / 2
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ux, uy = sx / math.sqrt(2), sy / math.sqrt(2)
        u = px * ux + py * uy
        v = px * -uy + py * ux
        yield sx, sy, u, v


def disc(r):
    ri = int(math.ceil(r))
    yy, xx = np.mgrid[-ri:ri + 1, -ri:ri + 1]
    return (xx * xx + yy * yy) <= r * r + 0.5


def edges(w, h, R=0.0):
    """Distance from the outer edge, rounded through radius R at the corners; and the per-axis distances."""
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    dx = np.minimum(xx, w - xx)
    dy = np.minimum(yy, h - yy)
    e = np.minimum(dx, dy)
    if R:
        cz = (dx < R) & (dy < R)
        e = np.where(cz, R - np.hypot(R - dx, R - dy), e)
    return e, dx, dy


def corner_centers(w, h, c):
    return [(c, c), (w - c, c), (c, h - c), (w - c, h - c)]


def ridge(e, a, b):
    """A half-round from a to b across the edge distance e, 0 to 1."""
    return np.sqrt(np.clip(1 - ((e - (a + b) / 2) / ((b - a) / 2)) ** 2, 0, 1))


def occlusion(hgt, r):
    """Darker in hollows: the height against its own blur."""
    return np.clip(1 + (hgt - ndimage.gaussian_filter(hgt, r)) * 0.32, 0.45, 1.15)

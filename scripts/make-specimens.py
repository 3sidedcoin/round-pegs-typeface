#!/usr/bin/env python3
"""Render the README specimen images from the built font.

    pip install -r scripts/requirements.txt && python3 scripts/make-specimens.py

Everything is drawn from fonts/ttf/RoundPegs-Regular.ttf: text is shaped with
HarfBuzz with each OpenType feature switched on or off, and glyphs are drawn
with FreeType (hinting off) at sizes that are multiples of 16px, so every cell
and half cell of the grid lands on whole pixels. Nothing is scaled after it is
drawn. Straight edges come out pure ink or pure paper; only the rounded corners
and fillets carry grey, because that is their real shape.

Counts, the version, feature names and the "new"/"redrawn" markers are read
from the font (and from the font at the previous release tag), never typed in.
Each feature image checks that the feature really changes the text it shows,
and stops with an error if it does not.

Writes documentation/specimens/*.png and *.gif (light and dark) and refreshes
the generated blocks in README.md. Release notes come from GitHub itself
(see .github/release.yml), so the README is where the pictures live.
"""
import argparse
import collections
import os
import re
import subprocess
import sys
import unicodedata

import freetype
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "fonts", "ttf", "RoundPegs-Regular.ttf")
OUT = os.path.join(ROOT, "documentation", "specimens")
README = os.path.join(ROOT, "README.md")
REPO = "3sidedcoin/round-pegs-typeface"

WIDTH = 1600          # image width in pixels; shown at half size (800) so it is 1:1 on 2x screens
SHOW_WIDTH = 800
MARGIN = 64
LABEL = 32            # label size: 4px cells

THEMES = {
    "light": {"bg": (247, 246, 241), "ink": (27, 27, 27), "accent": (214, 69, 18), "muted": (138, 136, 128)},
    "dark": {"bg": (13, 17, 23), "ink": (230, 237, 243), "accent": (255, 140, 80), "muted": (125, 133, 144)},
}
ROLES = ("muted", "ink", "accent")   # paint order


# --------------------------------------------------------------------------- font

class Font:
    def __init__(self, path):
        self.path = path
        self.tt = TTFont(path)
        self.upem = self.tt["head"].unitsPerEm
        self.cell = None
        self.hbface = hb.Face(hb.Blob.from_file_path(path))
        self.hbfont = hb.Font(self.hbface)
        self.ft = freetype.Face(path)
        self.cache = {}
        self.cmap = self.tt.getBestCmap()
        self.order = self.tt.getGlyphOrder()
        self.gid = {n: i for i, n in enumerate(self.order)}
        self.version = self.tt["name"].getDebugName(5).replace("Version ", "").split(";")[0].strip()
        self.name = self.tt["name"].getDebugName(1)

    def has(self, text):
        return all(ord(c) in self.cmap or c in " \n" for c in text)

    def shape(self, text, features=None):
        missing = [c for c in text if ord(c) not in self.cmap and not unicodedata.category(c).startswith("Z")]
        if missing:
            raise SystemExit(f"font has no glyph for {missing!r} (in {text!r})")
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, features or {})
        return [(i.codepoint, i.cluster, p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def bitmap(self, gid, size):
        key = (gid, size)
        if key not in self.cache:
            self.ft.set_pixel_sizes(0, size)
            self.ft.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
            g = self.ft.glyph
            bm = g.bitmap
            a = None
            if bm.rows and bm.width:
                a = np.array(bm.buffer, np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width].astype(np.float32) / 255
            self.cache[key] = (a, g.bitmap_left, g.bitmap_top)
        return self.cache[key]

    def bounds(self, name):
        g = self.tt["glyf"][name]
        if not hasattr(g, "xMin") or g.numberOfContours == 0:
            return None
        g.recalcBounds(self.tt["glyf"])
        return g.xMin, g.yMin, g.xMax, g.yMax

    def advance(self, name):
        return self.tt["hmtx"][name][0]


def px(units, size, upem=1024):
    v = units * size / upem
    if abs(v - round(v)) > 1e-6:
        raise SystemExit(f"{units} units at {size}px is {v}px, not a whole pixel; use a size that is a multiple of 16")
    return int(round(v))


# --------------------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, font, width=WIDTH, height=4000):
        self.font = font
        self.w, self.h = width, height
        self.layers = {r: np.zeros((height, width), np.float32) for r in ROLES}
        self.y = MARGIN

    def blit(self, a, x, y, role, alpha=1.0):
        h, w = a.shape
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        sub = self.layers[role][y0:y1, x0:x1]
        np.maximum(sub, a[y0 - y:y1 - y, x0 - x:x1 - x] * alpha, out=sub)

    def rect(self, x, y, w, h, role, alpha=1.0):
        self.blit(np.ones((h, w), np.float32), x, y, role, alpha)

    def frame(self, x, y, w, h, t, role, alpha=1.0):
        self.rect(x, y, w, t, role, alpha); self.rect(x, y + h - t, w, t, role, alpha)
        self.rect(x, y, t, h, role, alpha); self.rect(x + w - t, y, t, h, role, alpha)

    def glyph(self, gid, x, baseline, size, role="ink", alpha=1.0, font=None):
        f = font or self.font
        a, left, top = f.bitmap(gid, size)
        if a is not None:
            self.blit(a, x + left, baseline - top, role, alpha)

    def text(self, x, baseline, text, size, features=None, role="ink", roles=None, alpha=1.0):
        """Draw shaped text; roles(i, glyph) may pick a role per glyph. Returns width in px."""
        run = self.font.shape(text, features)
        pen = 0
        for i, (gid, cl, adv, xo, yo) in enumerate(run):
            r = roles(i, run) if roles else role
            self.glyph(gid, x + px(pen + xo, size), baseline - px(yo, size), size, r, alpha)
            pen += adv
        return px(pen, size)

    def width(self, text, size, features=None):
        return px(sum(g[2] for g in self.font.shape(text, features)), size)

    def label(self, x, baseline, text, role="muted"):
        return self.text(x, baseline, text.upper(), LABEL, role=role)

    def images(self, bottom=None):
        h = (bottom if bottom is not None else self.y) + MARGIN
        out = {}
        for theme, col in THEMES.items():
            img = np.empty((h, self.w, 3), np.float32)
            img[:] = col["bg"]
            for r in ROLES:
                a = self.layers[r][:h, :, None]
                img = img * (1 - a) + np.array(col[r], np.float32) * a
            out[theme] = Image.fromarray(np.clip(np.round(img), 0, 255).astype(np.uint8), "RGB")
        return out


def to_palette(img):
    """Lossless palette PNG when the image has 256 colours or fewer."""
    a = np.asarray(img)
    flat = (a[..., 0].astype(np.uint32) << 16) | (a[..., 1].astype(np.uint32) << 8) | a[..., 2]
    cols, idx = np.unique(flat, return_inverse=True)
    if len(cols) > 256:
        return img
    p = Image.fromarray(idx.reshape(flat.shape).astype(np.uint8), "P")
    pal = []
    for c in cols:
        pal += [int(c >> 16) & 255, int(c >> 8) & 255, int(c) & 255]
    p.putpalette(pal)
    return p


SAVED = {}


def save(name, imgs, alt):
    os.makedirs(OUT, exist_ok=True)
    for theme, img in imgs.items():
        path = os.path.join(OUT, f"{name}-{theme}.png")
        to_palette(img).save(path, optimize=True)
        SAVED[os.path.basename(path)] = os.path.getsize(path)
    SAVED.setdefault("_alt", {})[name] = (alt, imgs["light"].size)


# --------------------------------------------------------------------------- helpers

def diff_roles(base_run):
    """Role picker: accent for glyphs that differ (glyph or position) from base_run, matched by index."""
    def pick(i, run):
        if len(run) != len(base_run):
            return "accent" if run[i][0] != (base_run[i][0] if i < len(base_run) else None) else "ink"
        a, b = run[i], base_run[i]
        return "accent" if a[0] != b[0] else "ink"
    return pick


def moved_roles(base_run):
    """Accent for glyphs whose pen position moved compared with base_run."""
    def pos(run):
        p, out = 0, []
        for g in run:
            out.append(p + g[3]); p += g[2]
        return out
    bp = pos(base_run)

    def pick(i, run):
        return "accent" if pos(run)[i] != bp[i] else "ink"
    return pick


def changes(font, text, on, off):
    return font.shape(text, on) != font.shape(text, off)


def require(font, text, on, off, what):
    if not changes(font, text, on, off):
        raise SystemExit(f"{what}: {text!r} looks the same with and without the feature; not showing a claim the font does not make")


ALL_OFF = {"kern": False, "calt": False}


# --------------------------------------------------------------------------- images

CYRILLIC = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
AFRICAN = "ƁƆƊƎƏƐƖƗƘƝƲƳɄ", "ɓɔɗǝəɛɩɨƙɲʋƴʉ"      # capitals, lowercase


def make_header(font, stats):
    c = Canvas(font)
    big = 192
    c.y += px(640, big)
    c.text(MARGIN, c.y, "ROUND PEGS", big)
    c.y += 64 + px(640, 64)
    c.text(MARGIN, c.y, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", 64)
    c.y += 32 + px(640, 64)
    c.text(MARGIN, c.y, "abcdefghijklmnopqrstuvwxyz", 64)
    c.y += 32 + px(1024, 64)     # the breve of Й rises above the capitals
    c.text(MARGIN, c.y, CYRILLIC, 64)
    c.y += 32 + px(640, 64)
    c.text(MARGIN, c.y, CYRILLIC.lower(), 64)
    c.y += 32 + px(1024, 64)     # tails above, the hook of Ƙ below
    c.text(MARGIN, c.y, " ".join(AFRICAN), 64)
    c.y += 32 + px(1024, 64)     # the tail of ɲ hangs below the line
    c.text(MARGIN, c.y, "0123456789 ૦૧૨૩૪૫૬૭૮૯ ←↑→↓", 64)
    c.y += 32 + px(1152, 64)     # the ring of Å rises above the capitals
    c.text(MARGIN, c.y, "ÆØÅ ĖŪ́ ẞ ½ € ₹ ♥ ✓", 64)
    c.y += 64 + px(640, LABEL)
    c.label(MARGIN, c.y, f"version {font.version} · {stats['languages']} languages · {stats['chars']} characters · {stats['glyphs']} glyphs · SIL OFL 1.1")
    alt = (f"Round Pegs {font.version}: the name set large in the font's rounded pixel capitals, then the alphabet, "
           f"the lowercase, the Russian alphabet in capitals and lowercase, the African Latin letters, Latin and Gujarati digits, arrows and a line of accented letters and symbols.")
    save("header", c.images(), alt)


LETTER_PAIRS = ["LV", "LY", "LT", "ST", "Ta", "Yo", "Fd", "Ju", "7a", "fo", "ff", "oj", "rs", "ťa",
                "Го", "Ти", "Уд", "Рд", "Tɔ", "Ƴa", "ɗa", "ƖY"]
PUNCT = ".,"


def punct_pairs(font):
    """Every pair of a letter or figure with a period or comma that the font kerns, read from the font itself.

    Capitals come first, each with its period pair then its comma pair (F. F, J. J, ...), then lowercase (r. r,),
    then figures before the punctuation (7. 7,), then punctuation before figures and lowercase (.4 ,4 ... .f ,f).
    The Russian letters with their own drawing and the African ones follow the Latin ones.
    Accented letters kern like their base letter, so the picture leaves them out."""
    kerns = lambda t: changes(font, t, {}, {"kern": False})
    base = []
    caps = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
    lower = [chr(c) for c in range(ord("a"), ord("z") + 1)]
    african = [c for c in "".join(AFRICAN) if c != "ǝ"]
    russian = [c for c in CYRILLIC + CYRILLIC.lower() if font.cmap[ord(c)].startswith("uni04")]
    figs = [chr(c) for c in range(ord("0"), ord("9") + 1)]
    for ch in caps + lower + russian + african + figs:
        base += [ch + p for p in PUNCT if kerns(ch + p)]
    for ch in figs + lower:
        base += [p + ch for p in PUNCT if kerns(p + ch)]
    return base


def make_kerning(font):
    size = 96
    c = Canvas(font)
    letters = [p for p in LETTER_PAIRS if changes(font, p, {}, {"kern": False})]
    if len(letters) < len(LETTER_PAIRS):
        print("kerning: skipped pairs the font does not kern:", sorted(set(LETTER_PAIRS) - set(letters)))
    punct = punct_pairs(font)
    pairs = letters + punct
    colw, blockgap, cols = 16 * 12, 6 * 12, 3
    rowh = 10 * 12
    per_col = (len(pairs) + cols - 1) // cols
    c.y += px(640, LABEL)
    for b in range(cols):
        x = MARGIN + b * (2 * colw + blockgap)
        c.label(x, c.y, "kern off"); c.label(x + colw, c.y, "kern on", "accent")
    c.y += 3 * 12
    top = c.y
    for i, p in enumerate(pairs):
        b, r = i // per_col, i % per_col
        x = MARGIN + b * (2 * colw + blockgap)
        base = top + r * rowh + px(640, size)
        off = font.shape(p, {"kern": False})
        c.text(x, base, p, size, {"kern": False})
        c.text(x + colw, base, p, size, {}, roles=moved_roles(off))
    c.y = top + per_col * rowh
    before = list(dict.fromkeys(p[0] for p in punct if p[0] not in PUNCT))
    after = list(dict.fromkeys(p[1] for p in punct if p[0] in PUNCT))
    alt = ("Kerning off and on, side by side, for the pairs the font kerns: " + ", ".join(letters) + ", and the period "
           "and comma pairs " + " ".join(punct) + ". With kerning on, the second shape of each pair moves in (shown in colour): "
           "V, Y and T sit flush against the foot of L, the T's bar tucks over the S, lowercase meets T, Y, F, P, J and 7, "
           "o tucks under the hook of f and ff meets, j's hook tucks under the o, s tucks under the arm of r, "
           "a tucks under the wedge of ť, Russian letters meet the bar of Г and Т and д tucks in after У and Р, African letters follow their nearest Latin letter and tuck under the hook of ɗ, a period or comma tucks in after "
           + join_and(before) + ", and " + join_and(after) + " tuck in after a period or comma.")
    save("kerning", c.images(), alt)
    return letters + punct


def join_and(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


CALT_WORDS = ["PIXEL", "MILLION", "BALLOON", "ALLY", "MOON"]


def make_contextual(font):
    size = 96
    c = Canvas(font)
    c.y += px(640, LABEL)
    colx = MARGIN + 52 * 12
    c.label(MARGIN, c.y, "calt off"); c.label(colx, c.y, "calt on (default)", "accent")
    c.y += 4 * 12
    for w in CALT_WORDS:
        require(font, w, {"calt": True}, {"calt": False}, "calt")
        c.y += px(640, size)
        off = font.shape(w, {"calt": False})
        c.text(MARGIN, c.y, w, size, {"calt": False})
        c.text(MARGIN + 44 * 12, c.y, "→", size, role="muted")
        c.text(colx, c.y, w, size, {"calt": True}, roles=diff_roles(off))
        c.y += 4 * 12
    c.y -= 4 * 12
    alt = ("Contextual alternates: " + ", ".join(CALT_WORDS) + " set with calt off and then on. With calt on, "
           "an I between two letters becomes the slim one-cell I, an L before another L becomes the short L, "
           "and Os in a run take the narrow O; the changed letters are shown in colour.")
    save("contextual", c.images(), alt)


DLIG_WORDS = {"Th": "The", "ks": "Books", "st": "First", "ct": "Fact"}      # shown inside a word; the abbreviations stand alone


def liga_texts(font, tag):
    """What to type for every ligature in one of the font's features, read from the font (default capitals only)."""
    gsub = font.tt["GSUB"].table
    # lowest code point first: T, not the Cyrillic Т that shares its glyph
    rev = {n: chr(cp) for cp, n in sorted(font.cmap.items(), reverse=True)}
    todo = [i for r in gsub.FeatureList.FeatureRecord if r.FeatureTag == tag for i in r.Feature.LookupListIndex]
    seen, out = set(), set()
    while todo:
        i = todo.pop()
        if i in seen:
            continue
        seen.add(i)
        for st in gsub.LookupList.Lookup[i].SubTable:
            st = getattr(st, "ExtSubTable", st)
            if hasattr(st, "ligatures"):
                for first, ligs in st.ligatures.items():
                    for lig in ligs:
                        names = [first] + lig.Component
                        if all(n in rev for n in names):
                            out.add("".join(rev[n] for n in names))
            # a contextual rule points at the ligature lookup it applies
            rules = [st] if hasattr(st, "SubstLookupRecord") else []
            for sets in ("ChainSubRuleSet", "ChainSubClassSet"):
                for rs in getattr(st, sets, None) or []:
                    rules += (getattr(rs, "ChainSubRule", None) or getattr(rs, "ChainSubClassRule", None) or []) if rs else []
            for r in rules:
                todo += [rec.LookupListIndex for rec in r.SubstLookupRecord or []]
    return sorted(out, key=lambda t: (t.endswith("."), t))


def ligature_grid(font, c, tag, groups, off_label, on_label, size, arrow, on):
    """Two columns of words with a ligature feature off and then on; the ligatures are in the accent colour.
    arrow and on are where the arrow and the second word start, in cells."""
    cell = size // 8
    lig = lambda i, run: "accent" if "_" in font.order[run[i][0]] else "ink"
    colw = (WIDTH - 2 * MARGIN) // 2 // cell * cell
    arrow, on = arrow * cell, on * cell
    c.y += px(640, LABEL)
    for k in range(2):
        x = MARGIN + k * colw
        c.label(x, c.y, off_label); c.label(x + on, c.y, on_label, "accent")
    c.y += 4 * cell
    for items in groups:
        half = (len(items) + 1) // 2
        for i, w in enumerate(items):
            require(font, w, {tag: True}, {tag: False}, tag)
            x = MARGIN + (i // half) * colw
            base = c.y + (i % half) * 9 * cell + px(640, size)
            if c.width(w, size, {tag: False}) > arrow - cell or c.width(w, size, {tag: True}) > colw - on:
                raise SystemExit(f"{tag}: {w!r} is too wide for its column")
            c.text(x, base, w, size, {tag: False})
            c.text(x + arrow, base, "→", size, role="muted")
            c.text(x + on, base, w, size, {tag: True}, roles=lig)
        c.y += half * 9 * cell
    c.y -= 4 * cell


LIGA_WORDS = {"ff": "Coffee", "fi": "Profile", "fl": "Reflex", "ffi": "Office", "ffl": "Raffle", "fb": "Halfback",
              "fh": "Halfhour", "fk": "Kafka", "tt": "Kitty"}


def make_liga(font):
    c = Canvas(font)
    texts = sorted(liga_texts(font, "liga"), key=lambda t: list(LIGA_WORDS).index(t) if t in LIGA_WORDS else -1)
    missing = [t for t in texts if t not in LIGA_WORDS]
    if missing:
        raise SystemExit(f"liga: add a sample word to LIGA_WORDS for {missing}")
    words = [LIGA_WORDS[t] for t in texts]
    for t, w in zip(texts, words):
        want = "_".join(t)
        if want not in [font.order[g[0]] for g in font.shape(w)]:
            raise SystemExit(f"liga: {w!r} does not form the {t} ligature")
    ligature_grid(font, c, "liga", (words,), "liga off", "liga on (default)", 64, 38, 46)
    alt = ("Default ligatures: " + ", ".join(words) + " set with liga off and then on, for " + " ".join(texts) + ". With liga on, "
           "each group joins into one shape that is narrower than the letters side by side; the ligatures are shown in colour.")
    save("ligatures", c.images(), alt)


def make_dlig(font):
    c = Canvas(font)
    texts = liga_texts(font, "dlig")
    letters = [DLIG_WORDS.get(t, t) for t in texts if not t.endswith(".")]
    abbrs = [t for t in texts if t.endswith(".")]
    if not letters or not abbrs:
        raise SystemExit("dlig: nothing to show")
    ligature_grid(font, c, "dlig", (letters, abbrs), "dlig off (default)", "dlig on", 96, 27, 35)
    alt = ("Discretionary ligatures: " + ", ".join(letters) + " and the abbreviations " + " ".join(abbrs) + " set with dlig off "
           "and then on. With dlig on, Th, ks, st and ct join into one shape, and each abbreviation keeps its full-size capital and raises "
           "its last letter small over a bar or a dot that stands in for the period; the ligatures are shown in colour.")
    save("discretionary-ligatures", c.images(), alt)


FIGURES = ["1,111.11", "20,190.01", "71.41", "8,111.10", "4,215.90", "11.00"]


def make_figures(font):
    size = 64
    cell = 8
    c = Canvas(font)
    adv = px(font.advance("zero"), size)
    cols = max(len(f) for f in FIGURES)
    colw = cols * adv
    xs = [MARGIN, MARGIN + colw + 12 * cell]
    for f in FIGURES:
        require(font, f, {"pnum": True}, {}, "pnum")
    c.y += px(640, LABEL)
    c.label(xs[0], c.y, "tabular (default)"); c.label(xs[1], c.y, "proportional: pnum", "accent")
    c.y += 3 * cell
    top = c.y
    rowh = 9 * cell
    h = rowh * len(FIGURES)
    for x in xs:   # faint bands on the tabular column grid, so drift is easy to see
        for k in range(cols):
            if k % 2 == 0:
                c.rect(x + k * adv, top, adv, h, "muted", 0.14)
    for i, f in enumerate(FIGURES):
        base = top + i * rowh + 2 * cell + px(640, size)
        right = xs[0] + colw
        c.text(right - c.width(f, size), base, f, size)
        right = xs[1] + colw
        tab = font.shape(f)
        c.text(right - c.width(f, size, {"pnum": True}), base, f, size, {"pnum": True}, roles=diff_roles(tab))
    c.y = top + h
    alt = ("Figures: the same column of numbers set right-aligned with the default tabular figures and with "
           "proportional figures (pnum). In the tabular column every digit sits in its own band; with pnum the narrower 1 "
           "(in colour) closes up and the columns drift.")
    save("figures", c.images(), alt)


# feature, how it is labelled, sample; only the part in [brackets] takes the feature
SMALL_FIGURES = [("frac", "frac", "[3/16]"), ("frac", "frac", "2 [5/8]"), ("sups", "sups", "E=mc[2]"), ("sups", "sups", "Ca[2+]"),
                 ("subs", "subs, sinf", "H[2]O"), ("subs", "subs, sinf", "C[6]H[12]O[6]"),
                 ("numr", "numr", "[0123456789]"), ("dnom", "dnom", "[0123456789]")]


def make_small_figures(font):
    size = 64
    cell = 8
    c = Canvas(font)
    xs = [MARGIN, MARGIN + 36 * cell, MARGIN + 96 * cell, MARGIN + 112 * cell]
    c.y += px(640, LABEL)
    for x, t in zip((xs[0], xs[1], xs[3]), ("feature", "typed", "with the feature")):
        c.label(x, c.y, t, "accent" if x == xs[3] else "muted")
    c.y += 2 * cell
    shown = []
    for tag, name, sample in SMALL_FIGURES:
        word, spans = "", []
        for part in re.split(r"(\[[^\]]*\])", sample):
            if part.startswith("["):
                spans.append((len(word), len(word) + len(part) - 2, True))
                part = part[1:-1]
            word += part
        on = {tag: spans}
        require(font, word, on, {}, tag)
        inside = lambda i, run: "accent" if any(a <= run[i][1] < b for a, b, _ in spans) else "ink"
        top = c.y
        c.rect(MARGIN, top, WIDTH - 2 * MARGIN, 2, "muted", 0.25)
        base = top + 5 * cell + px(640, size)     # room for the raised figures
        c.label(xs[0], base - (px(640, size) - px(640, LABEL)) // 2, name, "ink")
        c.text(xs[1], base, word, size)
        c.text(xs[2], base, "→", size, role="muted")
        c.text(xs[3], base, word, size, on, roles=inside)
        c.y = top + 14 * cell
        shown.append(f"{word} ({name})")
    alt = ("Fractions, superiors and inferiors, as typed and then with the feature on: " + "; ".join(shown) + ". frac builds a "
           "stacked fraction, sups raises small figures, subs and sinf lower them, and numr and dnom give the numerator and "
           "denominator figures on their own. The changed characters are shown in colour.")
    save("small-figures", c.images(), alt)


MARKS = "\u0301\u0300\u0302\u0303\u0308\u030A\u030C\u0306\u0304\u0307\u030B\u0327\u0323\u0331\u0328\u0326"
MARK_BASES = "QXWMBZHKJ"
# Lithuanian accented capitals with a tone mark, a top accent stacked on a dot above (mkmk)
STACKS = ["E\u0307\u0301", "U\u0304\u0301", "I\u0307\u0301", "Q\u0307\u0301", "M\u0307\u0303", "X\u0307\u0300",
          "W\u0307\u0304", "K\u0307\u030C", "Z\u0307\u0302"]
# Yoruba: a tone mark on a letter with a dot below
YORUBA = ["\u1eb8\u0301", "\u1ecc\u0300", "\u1eb9\u0301", "\u1ecd\u0300"]


# lowercase: i and j drop their dot under a combining accent (also past an ogonek, Lithuanian), and the
# letters whose caron becomes a slanted wedge beside the ascender (shown whole, in ink)
LOWER_MARKS = ["j\u0301", "i\u030B", "j\u0303", "i\u0328\u0300", "i\u0328\u0301", "\u010f", "\u013e", "\u0165", "\u013d"]


def stacked(font, s):
    """True when the last mark sits raised on top of another accent, placed by mark or mkmk."""
    run = font.shape(s)
    return (len(run) > 1 and run[-1][4] > 0 and
            (run != font.shape(s, {"mkmk": False}) or run != font.shape(s, {"mark": False})))


def uses_gpos(font, s, feat):
    run = font.shape(s)
    return len(run) > 1 and run != font.shape(s, {feat: False})


def make_marks(font):
    size = 96
    c = Canvas(font)
    singles, used = [], set()
    k = 0
    for m in MARKS:
        if not font.has(m):
            continue
        for j in range(len(MARK_BASES)):
            b = MARK_BASES[(k + j) % len(MARK_BASES)]
            if b == "Q" and m in "\u0327\u0323\u0331":
                continue  # the tail is in the way of a mark below
            if uses_gpos(font, b + m, "mark"):
                singles.append(b + m); k += j + 1
                break
    singles = singles[:14]
    stacks = [s for s in STACKS if font.has(s) and stacked(font, s)][:8]
    stacks += [s for s in YORUBA if uses_gpos(font, s, "mark")]
    if not singles or not stacks:
        raise SystemExit("marks: nothing to show")
    lower = [s for s in LOWER_MARKS if font.has(s)]
    for title, items, extra in (("single marks: a capital + a combining accent, placed by mark", singles, 0),
                                ("stacked marks: accents on a dot above (mkmk), Lithuanian and Yoruba", stacks, 1),
                                ("lowercase: i and j lose their dot under an accent (ccmp), and the wedge caron", lower, 0)):
        if not items:
            continue
        c.y += px(640, LABEL)
        c.label(MARGIN, c.y, title)
        c.y += 3 * 12 + px(1280 if extra else 1024, size)
        x = MARGIN
        for s in items:
            w = c.text(x, c.y, s, size, roles=lambda i, run: "ink" if i == 0 else "accent")
            x += max(w, 6 * 12) + 3 * 12
        c.y += 4 * 12
    names = lambda items: ", ".join(unicodedata.normalize("NFC", s) if len(unicodedata.normalize("NFC", s)) == 1 else
                                    s[0] + " with " + " and ".join(unicodedata.name(m).replace("COMBINING ", "").lower() for m in s[1:])
                                    for s in items)
    alt = ("Mark positioning. First row: capitals with a single combining accent placed by the font's mark feature (" +
           names(singles) + "). Second row: two accents stacked, a tone mark over Lithuanian capitals and accents placed on a dot above by mark-to-mark positioning, and Yoruba tone marks on letters with a dot below (" + names(stacks) +
           "). Third row: lowercase i and j losing their dot under an accent, including past an ogonek (" + names(lower) +
           "), where ď ľ ť Ľ carry a slanted wedge beside the stem instead of a caron. Accents are shown in colour.")
    save("marks", c.images(), alt)
    return singles, stacks


SET_WORDS = {"ss01": "RIVER", "ss02": "1111", "ss03": "BABY", "ss04": "PEPPER", "ss05": "I, II", "ss06": "2000",
             "ss07": "44", "ss08": "R&D", "ss09": "KAYAK", "ss10": "HAND 24"}


def stylistic_sets(font):
    gsub = font.tt["GSUB"].table
    out = []
    for rec in gsub.FeatureList.FeatureRecord:
        tag = rec.FeatureTag
        if not re.fullmatch(r"ss\d\d", tag):
            continue
        fp = rec.Feature.FeatureParams
        name = font.tt["name"].getDebugName(fp.UINameID) if fp else tag
        out.append((tag, name))
    return sorted(set(out))


def make_sets(font):
    size = 64
    cell = 8
    c = Canvas(font)
    sets = stylistic_sets(font)
    namew = max(c.width(f"{t} {n}".upper(), LABEL) + 4 * 4 for t, n in sets)
    x1 = MARGIN + -(-(namew + 4 * cell) // cell) * cell     # first glyph column clears the longest set name
    xs = [MARGIN, x1, x1 + 22 * cell, x1 + 46 * cell, x1 + 90 * cell]
    c.y += px(640, LABEL)
    for x, t in zip(xs, ["set", "default", "alternate", "word", "with the set"]):
        c.label(x, c.y, t, "accent" if t in ("alternate", "with the set") else "muted")
    c.y += 2 * cell
    rowh = 11 * cell
    for tag, name in sets:
        word = SET_WORDS.get(tag)
        if not word:
            raise SystemExit(f"{tag}: add a sample word to SET_WORDS")
        require(font, word, {tag: True}, {}, tag)
        if c.width(word, size) > xs[4] - xs[3] - 2 * cell or c.width(word, size, {tag: True}) > WIDTH - MARGIN - xs[4] + cell:
            raise SystemExit(f"{tag}: {word!r} is too wide for its column; pick a shorter word in SET_WORDS")
        run0, run1 = font.shape(word), font.shape(word, {tag: True})
        k = next(i for i, (a, b) in enumerate(zip(run0, run1)) if a[0] != b[0])
        ch = word[run0[k][1]]
        top = c.y
        c.rect(MARGIN, top, WIDTH - 2 * MARGIN, 2, "muted", 0.25)
        base = top + 3 * cell + px(640, size)
        lb = base - (px(640, size) - px(640, LABEL)) // 2
        w = c.label(xs[0], lb, tag, "ink")
        c.label(xs[0] + w + 4 * 4, lb, name)
        c.text(xs[1], base, ch, size)
        c.text(xs[2], base, ch, size, {tag: True}, role="accent")
        c.text(xs[3], base, word, size)
        c.text(xs[4], base, word, size, {tag: True}, roles=diff_roles(run0))
        c.y = top + rowh
    alt = (f"Stylistic sets ss01 to {sets[-1][0]}, one per row: the set's name, the default and the alternate shape, then a sample "
           "word with and without the set (" + "; ".join(f"{t} {n}: {SET_WORDS[t]}" for t, n in sets) +
           "). Alternate shapes are shown in colour.")
    save("stylistic-sets", c.images(), alt)
    return sets


BOARD = [  # time, destination, gate (right-aligned), direction
    ("08:45", "MUMBAI", "12", "↑"),
    ("૦૯:૪૫", "AHMEDABAD", "૧૪", "→"),
    ("10:10", "DELHI", "07", "←"),
    ("11:30", "SURAT", "૨૩", "↗"),
]


def make_in_use(font):
    size = 64
    cell = 8
    c = Canvas(font)
    c.y += px(640, LABEL)
    c.label(MARGIN, c.y, "a departure board: Latin and Gujarati digits share one tabular width")
    c.y += 4 * cell + px(640, size)
    c.text(MARGIN, c.y, "DEPARTURES", size, role="accent")
    cols = [MARGIN, MARGIN + 34 * cell, MARGIN + 104 * cell, MARGIN + 116 * cell]
    for t, city, gate, arrow in BOARD:
        c.y += 4 * cell + px(640, size)
        c.text(cols[0], c.y, t, size)
        c.text(cols[1], c.y, city, size)
        c.text(cols[2] - c.width(gate, size), c.y, gate, size)
        c.text(cols[3], c.y, arrow, size, role="accent")
    c.y += 6 * cell + px(640, LABEL)
    c.label(MARGIN, c.y, "signs and prices")
    c.y += 4 * cell + px(640, size)
    c.text(MARGIN, c.y, "← EXIT   ↑ PLATFORM ૩   LIFT ↗", size)
    c.y += 4 * cell + px(640, size)
    c.text(MARGIN, c.y, "₹ ૧,૨૫૦  =  ₹ 1,250", size)
    alt = ("Round Pegs in use: a departure board with times and gate numbers in Latin and Gujarati digits lined up in "
           "columns and arrows for directions, a sign reading 'Exit, Platform ૩, Lift' with arrows, and the same price "
           "in Gujarati and Latin digits.")
    save("in-use", c.images(), alt)


# --- character set

GROUPS = ["Letters", "Accented letters", "African letters", "Russian", "Figures", "Gujarati digits", "Punctuation", "Currency", "Maths",
          "Arrows", "Symbols", "Accents and marks", "Alternates"]


def group_of(cp):
    ch = chr(cp)
    cat = unicodedata.category(ch)
    name = unicodedata.name(ch, "")
    if 0x0AE6 <= cp <= 0x0AEF:
        return "Gujarati digits"
    if ch in "".join(AFRICAN):
        return "African letters"
    if 0x0400 <= cp <= 0x04FF:
        return "Russian"
    if 0x2190 <= cp <= 0x21FF or 0x27F0 <= cp <= 0x27FF or 0x2B00 <= cp <= 0x2BFF:
        return "Arrows"
    if cat.startswith("M") or cat == "Sk" or (cat == "Lm" and cp in range(0x02B0, 0x0300)):
        return "Accents and marks"
    if cat == "Sc":
        return "Currency"
    if cat == "Sm" or "GREEK" in name or cp in (0x2202, 0x2206, 0x220F, 0x2211, 0x221E, 0x222B, 0x00B5):
        return "Maths"
    if cat.startswith("N"):
        return "Figures"
    if cat.startswith("L"):
        d = unicodedata.decomposition(ch)
        if d.startswith("<super>"):
            return "Symbols"
        return "Accented letters" if d and not (0x41 <= cp <= 0x5A) else "Letters"
    if cat.startswith("P"):
        return "Punctuation"
    return "Symbols"


def glyph_groups(font):
    rev = collections.defaultdict(list)
    for cp, n in font.cmap.items():
        rev[n].append(cp)
    groups = collections.OrderedDict((g, []) for g in GROUPS)
    for n in font.order:
        if n in (".notdef",):
            continue
        cps = rev.get(n)
        if not cps or n == "I.ss05":     # the slim I is also the palochka
            if font.bounds(n):
                groups["Alternates"].append((n, None))
            continue
        cp = sorted(cps, key=lambda c: (chr(c).islower(), c))[0]
        if font.bounds(n) is None:
            continue  # spaces
        groups[group_of(cp)].append((n, cp))
    for g in groups:
        if g != "Alternates":
            groups[g].sort(key=lambda t: t[1])
    return groups


def make_charset(font, delta):
    size = 48
    cell = 6
    c = Canvas(font, height=8000)
    groups = glyph_groups(font)
    ymax = max(font.bounds(n)[3] for g in groups.values() for n, _ in g)
    ymin = min(font.bounds(n)[1] for g in groups.values() for n, _ in g)
    above, below = -(-ymax // 128), -(-(-ymin) // 128)
    tile_w = 10 * cell
    tile_h = (above + below + 1) * cell
    per_row = (WIDTH - 2 * MARGIN) // tile_w
    new, redrawn = set(delta.get("new", [])), set(delta.get("redrawn", []))
    # legend
    c.y += px(640, LABEL)
    x = MARGIN
    if delta.get("prev"):
        c.rect(x, c.y - 2 * cell, 2 * cell, 2 * cell, "accent"); x += 4 * cell
        x += c.label(x, c.y, f"new since {delta['prev']}", "ink") + 6 * cell
        c.frame(x, c.y - 2 * cell, 2 * cell, 2 * cell, 3, "accent"); x += 4 * cell
        c.label(x, c.y, f"redrawn since {delta['prev']}", "ink")
        c.y += 4 * 4
    for g, items in groups.items():
        if not items:
            continue
        c.y += 8 * cell + px(640, LABEL)     # space above each group label
        c.label(MARGIN, c.y, f"{g} ({len(items)})")
        c.y += 4 * cell                       # space between the label and its glyphs
        for i, (n, cp) in enumerate(items):
            col, row = i % per_row, i // per_row
            if col == 0 and i:
                c.y += tile_h
            tx = MARGIN + col * tile_w
            base = c.y + above * cell
            b = font.bounds(n)
            ink_w = b[2] - b[0]
            off = ((tile_w * 1024 // size - ink_w) // 2 - b[0]) // 64 * 64
            role = "accent" if n in new or n in redrawn else "ink"
            if cp is not None and unicodedata.category(chr(cp)).startswith("M") and 0x25CC in font.cmap:
                # combining marks are shown on the dotted circle, placed by the mark feature
                c.text(tx + 2 * cell, base, "\u25CC" + chr(cp), size,
                       roles=lambda i, run: "muted" if i == 0 else role)
            else:
                c.glyph(font.gid[n], tx + px(off, size), base, size, role)
            if n in new:
                c.rect(tx, c.y + cell, 2 * cell, 2 * cell, "accent")
            elif n in redrawn:
                c.frame(tx, c.y + cell, 2 * cell, 2 * cell, 3, "accent")
        c.y += tile_h
    total = sum(len(v) for v in groups.values())
    alt = (f"Character sheet of Round Pegs {font.version}: every glyph with ink, {total} in all, grouped as " +
           ", ".join(f"{g.lower()} ({len(v)})" for g, v in groups.items() if v) + "." +
           (f" Glyphs added since {delta['prev']} are in colour with a filled square, and glyphs redrawn since then are in colour with an outlined square: "
            f"{len(new)} new, {len(redrawn)} redrawn." if delta.get("prev") else ""))
    save("charset", c.images(), alt)
    return groups


# --- changes since the previous release

def describe(font, n):
    """'two' -> '2', 'uni01EA' -> 'Ǫ ǫ', 'one.ss02.pnum' -> '1 (ss02, pnum)'."""
    rev = collections.defaultdict(list)
    for cp, g in font.cmap.items():
        rev[g].append(cp)
    base, _, suffix = n.partition(".")
    cps = sorted(rev.get(n) or rev.get(base) or [])
    text = " ".join(chr(cp) for cp in cps) if cps else base
    return text + (f" ({suffix.replace('.', ', ')})" if suffix and not rev.get(n) else "")


def make_changes_grid(font, prev, delta, items, c, size, cell):
    """Too many changes for one row each (a big release such as the 2.000 lowercase): the new and redrawn
    glyphs in a grid, in colour, without before/after pairs or labels."""
    size = 64
    gw = px(max(font.advance(n) for n, _ in items), size) + cell
    cols = (WIDTH - 2 * MARGIN) // gw
    c.y += px(640, LABEL)
    c.label(MARGIN, c.y, f"{len(items)} glyphs new or redrawn in {font.version}")
    top = c.y + 2 * cell
    tall = px(max(1024, max((font.bounds(n) or (0, 0, 0, 0))[3] for n, _ in items)), size)   # the ring rises past the accents
    rowh = tall + 3 * cell
    for i, (n, kind) in enumerate(items):
        x = MARGIN + (i % cols) * gw
        base = top + (i // cols) * rowh + tall
        c.glyph(font.gid[n], x, base, size, "accent")
    c.y = top + ((len(items) + cols - 1) // cols) * rowh + 2 * cell
    new = [describe(font, n) for n, k in items if k == "new"]
    red = [describe(font, n) for n, k in items if k == "redrawn"]
    alt = (f"What changed from {delta['prev']} to {font.version}, drawn in colour: "
           + (f"{len(new)} new glyphs ({' '.join(new)})" if new else "")
           + (f" and {len(red)} redrawn ({' '.join(red)})" if red else "") + ".")
    save("changes", c.images(), alt)
    return items


def make_changes(font, prev, delta):
    if not prev or not (delta["new"] or delta["redrawn"]):
        return None
    size = 96
    cell = 12
    c = Canvas(font)
    rev = collections.defaultdict(list)
    for cp, n in font.cmap.items():
        rev[n].append(cp)
    items = [(n, "redrawn") for n in delta["redrawn"]] + [(n, "new") for n in delta["new"]]
    widest = max([prev.advance(n) for n, k in items if k == "redrawn"] + [font.advance(n) for n, _ in items])
    gw = px(widest, size) + 2 * cell            # one glyph column
    gw = max(gw, max(c.width(v.upper(), LABEL) for v in (delta["prev"], font.version)) + 2 * cell)
    if len(items) > 24:
        return make_changes_grid(font, prev, delta, items, c, size, cell)
    colw = (WIDTH - 2 * MARGIN) // 2
    half = (len(items) + 1) // 2
    c.y += px(640, LABEL)
    for k in range(2 if len(items) > 1 else 1):
        x = MARGIN + k * colw
        c.label(x, c.y, delta["prev"]); c.label(x + gw, c.y, font.version, "accent")
    c.y += 2 * cell
    rowh = 11 * cell
    top = c.y
    for i, (n, kind) in enumerate(items):
        x = MARGIN + (i // half) * colw
        base = top + (i % half) * rowh + 2 * cell + px(768, size)
        c.rect(x, base, 2 * gw - 2 * cell, 2, "muted", 0.35)   # baseline
        if kind == "redrawn":
            c.glyph(prev.gid[n], x, base, size, "ink", font=prev)
        else:
            c.label(x, base, "new", "muted")
        c.glyph(font.gid[n], x + gw, base, size, "accent")
        cps = sorted(rev.get(n, []))
        desc = describe(font, n) + ("  " + ", ".join(f"U+{cp:04X}" for cp in cps) if cps else "")
        c.label(x + 2 * gw, base - 2 * cell, desc, "muted")
    c.y = top + half * rowh
    parts = []
    if delta["redrawn"]:
        parts.append("each redrawn glyph before and after (" + "; ".join(describe(font, n) for n in delta["redrawn"]) + ")")
    if delta["new"]:
        parts.append("the new glyphs (" + "; ".join(describe(font, n) for n in delta["new"]) + ")")
    alt = (f"What changed from {delta['prev']} to {font.version}: " + " and ".join(parts) +
           ", drawn on a baseline with the new drawing in colour.")
    save("changes", c.images(), alt)
    return items


# --- languages

def language_counts(path):
    import shaperglot
    from importlib.metadata import version
    checker = shaperglot.Checker(path)
    counts = collections.Counter()
    for lang in shaperglot.Languages():
        counts[str(checker.check(lang).support_level)] += 1
    # "complete" is a language with nothing at all left to add; the README counts it as fully supported
    return counts["supported"] + counts["complete"], counts["incomplete"], version("shaperglot")


def make_languages(font, full, more, sgv):
    c = Canvas(font)
    big = 192
    cell = 24
    c.y += px(640, big)
    l1, l2 = "languages fully supported", "more with all their main letters"
    w = max(c.width(str(full), big), c.width(l1.upper(), LABEL))
    x2 = MARGIN + w + 4 * cell
    c.text(MARGIN, c.y, str(full), big)
    c.text(x2, c.y, f"+{more}", big, role="accent")
    c.y += cell + px(640, LABEL)
    c.label(MARGIN, c.y, l1, "ink")
    c.label(x2, c.y, l2, "accent")
    c.y += 4 * cell
    sq, gap = 16, 8
    per_row = (WIDTH - 2 * MARGIN + gap) // (sq + gap)
    for i in range(full + more):
        x = MARGIN + (i % per_row) * (sq + gap)
        y = c.y + (i // per_row) * (sq + gap)
        c.rect(x, y, sq, sq, "ink" if i < full else "accent")
    c.y += ((full + more + per_row - 1) // per_row) * (sq + gap) + cell + px(640, LABEL)
    c.label(MARGIN, c.y, f"one square per language · checked with shaperglot {sgv} on version {font.version}")
    alt = (f"Language coverage: {full} languages fully supported, and {more} more with all their main letters, "
           f"drawn as one square per language. Checked with shaperglot {sgv} on version {font.version}.")
    save("languages", c.images(), alt)


# --- animation

def save_gif(name, frames, duration, alt):
    """frames: theme -> list of images. duration: milliseconds, one number or one per frame."""
    for t, fr in frames.items():
        # one shared exact palette across frames
        arr = np.stack([np.asarray(f) for f in fr])
        flat = (arr[..., 0].astype(np.uint32) << 16) | (arr[..., 1].astype(np.uint32) << 8) | arr[..., 2]
        cols, idx = np.unique(flat, return_inverse=True)
        if len(cols) > 256:
            raise SystemExit(f"{name}: more than 256 colours")
        pal = []
        for col in cols:
            pal += [int(col >> 16) & 255, int(col >> 8) & 255, int(col) & 255]
        idx = idx.reshape(flat.shape).astype(np.uint8)
        ims = []
        for k in range(len(fr)):
            p = Image.fromarray(idx[k], "P"); p.putpalette(pal); ims.append(p)
        path = os.path.join(OUT, f"{name}-{t}.gif")
        ims[0].save(path, save_all=True, append_images=ims[1:], duration=duration, loop=0, optimize=False, disposal=1)
        SAVED[os.path.basename(path)] = os.path.getsize(path)
    SAVED.setdefault("_alt", {})[name] = (alt, frames["light"][0].size)


# made-up shop signs; every abbreviation in them has a ligature
SIGNS = [("Mehta & Co. Pvt. Ltd.", "Estd. 1984"),
         ("Dr. & Mrs. Rao", "12 Hill Rd."),
         ("Mr. Bun, Baker", "St. John Str."),
         ("Std. Paper Bd. Co.", "Regd.  Est. 1971")]


def make_signs(font):
    size = 128
    cell = 16
    abbrs = sorted((t for t in liga_texts(font, "dlig") if t.endswith(".")), key=len, reverse=True)
    find = re.compile(r"(?<!\S)(?:" + "|".join(map(re.escape, abbrs)) + ")")
    lig = lambda i, run: "accent" if "_" in font.order[run[i][0]] else "ink"
    frames, times = {t: [] for t in THEMES}, []
    for sign in SIGNS:
        spots = [(k, m.start(), m.end()) for k, line in enumerate(sign) for m in find.finditer(line)]
        # as typed, then the ligatures form one after another, then a pause on the finished sign
        for n in range(len(spots) + 1):
            c = Canvas(font)
            c.label(MARGIN, c.y + px(640, LABEL), "as typed" if n == 0 else "with dlig", "muted" if n == 0 else "accent")
            c.y += px(640, LABEL) + 3 * cell
            x, y, w, h = MARGIN, c.y, (WIDTH - 2 * MARGIN) // cell * cell, 25 * cell
            c.rect(x + cell, y, w - 2 * cell, cell, "ink"); c.rect(x + cell, y + h - cell, w - 2 * cell, cell, "ink")
            c.rect(x, y + cell, cell, h - 2 * cell, "ink"); c.rect(x + w - cell, y + cell, cell, h - 2 * cell, "ink")
            for k, line in enumerate(sign):
                done = [(a, b, True) for kk, a, b in spots[:n] if kk == k]
                on = {"dlig": done} if done else {}
                got = sum("_" in font.order[g[0]] for g in font.shape(line, on))
                if got != len(done):
                    raise SystemExit(f"signs: {line!r} forms {got} ligatures, expected {len(done)}")
                if c.width(line, size, on) > w - 8 * cell:
                    raise SystemExit(f"signs: {line!r} is too wide for the sign")
                c.text(x + 4 * cell, y + (5 + 10 * k) * cell + px(640, size), line, size, on, roles=lig)
            c.y = y + h
            for a in c.layers.values():      # corner greys in 32 steps, so the colours fit a GIF palette exactly
                np.round(a * 32, out=a); a /= 32
            for t, img in c.images().items():
                frames[t].append(img)
            times.append(1100 if n == 0 else 1900 if n == len(spots) else 450)
    alt = ("Animation of four made-up shop signs, " + "; ".join(" ".join(re.sub(" +", " ", l) for l in s) for s in SIGNS) + ". Each appears as "
           "typed, then its abbreviations turn into ligatures one after another: the capital stays full size and the last letter "
           "is raised over a bar or a dot that was the period. The ligatures are in colour.")
    save_gif("signs", frames, times, alt)



def make_demo(font):
    size = 64
    line = "PIXEL BALLOON, LYNX VOLT. 2011"
    sets_all = {t: True for t, _ in stylistic_sets(font)}
    states = [("kern off, calt off", {"kern": False, "calt": False}),
              ("kern on", {"calt": False}),
              ("kern on, calt on (the default)", {}),
              ("default + ss01 to " + max(sets_all), dict(sets_all))]
    frames = {t: [] for t in THEMES}
    prev_run = None

    def positions(run):
        """Per glyph: its id and how far kerning moved it, so only glyphs that changed are tinted."""
        out, kern_prev = [], 0
        for g in run:
            # (glyph, its own kerning/offset); kerning shows up as an advance change on the glyph before
            out.append((g[0], g[3], g[4], kern_prev))
            kern_prev = g[2] - font.tt["hmtx"][font.order[g[0]]][0]
        return out
    for label, feat in states:
        c = Canvas(font, height=400)
        c.y += px(640, LABEL)
        c.label(MARGIN, c.y, label, "accent")
        c.y += 4 * 8 + px(640, size)
        run = font.shape(line, feat)
        if prev_run is not None and run == prev_run:
            raise SystemExit(f"demo: state {label!r} changes nothing")
        if c.width(line, size, feat) > WIDTH - 2 * MARGIN:
            raise SystemExit("demo: line too wide")
        before = positions(prev_run) if prev_run else None
        c.text(MARGIN, c.y, line, size, feat,
               roles=lambda i, r: "accent" if before and positions(r)[i] != before[i] else "ink")
        prev_run = run
        for t, img in c.images().items():
            frames[t].append(img)
    alt = ("Animation cycling one line, PIXEL BALLOON, LYNX VOLT. 2011, through four states: kerning and contextual "
           "alternates off, kerning on, contextual alternates on (the default), and all " + str(len(sets_all)) + " stylistic sets on. "
           "Letters that changed from the previous state are in colour.")
    save_gif("demo", frames, 1400, alt)


# --------------------------------------------------------------------------- delta and README

def version_key(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def previous_release(font, explicit):
    if explicit:
        from fontTools.ttLib import TTFont
        return explicit, "v" + f"{TTFont(explicit)['head'].fontRevision:.3f}"
    try:
        tags = subprocess.run(["git", "-C", ROOT, "tag", "--list", "v*"], capture_output=True, text=True, check=True).stdout.split()
    except Exception:
        return None, None
    older = sorted((t for t in tags if version_key(t) < version_key(font.version)), key=version_key)
    if not older:
        return None, None
    tag = older[-1]
    data = subprocess.run(["git", "-C", ROOT, "show", f"{tag}:fonts/ttf/RoundPegs-Regular.ttf"], capture_output=True)
    if data.returncode:
        return None, None
    path = os.path.join(OUT, ".previous.ttf")
    os.makedirs(OUT, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data.stdout)
    return path, tag


def glyph_delta(font, prev, tag):
    if not prev:
        return {"new": [], "redrawn": [], "prev": None}
    g, pg = font.tt["glyf"], prev.tt["glyf"]
    new, redrawn = [], []
    # a glyph that was only renamed (same code point) is matched to its old name, not counted as new
    prev_by_cp = {cp: n for cp, n in prev.cmap.items()}
    renamed = {}
    for cp, n in font.cmap.items():
        if n not in pg.glyphs and cp in prev_by_cp and prev_by_cp[cp] not in g.glyphs:
            renamed[n] = prev_by_cp[cp]
    # ... and so is a renamed alternate (2.006 renumbered the stylistic sets): same base name, same outline
    gone = [o for o in prev.order if o not in g.glyphs and o not in renamed.values()]
    for n in font.order:
        if n in pg.glyphs or n in renamed or "." not in n:
            continue
        for o in gone:
            if o.split(".")[0] == n.split(".")[0] and font.tt["hmtx"][n] == prev.tt["hmtx"][o]:
                a, b = g[n].getCoordinates(g), pg[o].getCoordinates(pg)
                if list(a[0]) == list(b[0]) and list(a[1]) == list(b[1]):
                    renamed[n] = o; gone.remove(o); break
    for n in font.order:
        if n not in pg.glyphs and n not in renamed:
            new.append(n)
            continue
        o = renamed.get(n, n)
        a, b = g[n].getCoordinates(g), pg[o].getCoordinates(pg)
        if list(a[0]) != list(b[0]) or list(a[1]) != list(b[1]) or font.tt["hmtx"][n] != prev.tt["hmtx"][o]:
            redrawn.append(n)
    return {"new": new, "redrawn": redrawn, "prev": tag.lstrip("v") if tag else "the previous release"}


def picture(name, ext="png"):
    """A picture element with light and dark sources; paths are relative so they work on main, forks and tags."""
    alt, (w, h) = SAVED["_alt"][name]
    base = f"documentation/specimens/{name}"
    alt = alt.replace('"', "&quot;")
    return (f'<picture>\n'
            f'  <source media="(prefers-color-scheme: dark)" srcset="{base}-dark.{ext}">\n'
            f'  <img src="{base}-light.{ext}" width="{SHOW_WIDTH}" alt="{alt}">\n'
            f'</picture>')


def update_readme(values, keep=frozenset()):
    """Replace <!-- auto:KEY -->...<!-- /auto --> blocks in README.md."""
    text = open(README, encoding="utf-8").read()
    unknown = set()

    def sub(m):
        key = m.group(1)
        if key not in values:
            if key not in keep:
                unknown.add(key)
            return m.group(0)
        return f"<!-- auto:{key} -->{values[key]}<!-- /auto -->"
    new = re.sub(r"<!-- auto:([\w-]+) -->.*?<!-- /auto -->", sub, text, flags=re.S)
    if unknown:
        raise SystemExit(f"README has auto blocks the script does not know: {sorted(unknown)}")
    with open(README, "w", encoding="utf-8") as fh:
        fh.write(new)


# --------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--previous", help="font file of the previous release (default: the font at the newest older git tag)")
    args = ap.parse_args()

    font = Font(FONT)
    stats = {"glyphs": len(font.order), "chars": len(font.cmap)}
    prev_path, tag = previous_release(font, args.previous)
    prev = Font(prev_path) if prev_path else None
    delta = glyph_delta(font, prev, tag or (args.previous and "the previous release"))
    if prev_path and prev_path.endswith(".previous.ttf"):
        os.remove(prev_path)

    full, more, sgv = language_counts(FONT)
    stats["languages"] = full
    make_header(font, stats)
    changed = make_changes(font, prev, delta)
    pairs = make_kerning(font)
    make_contextual(font)
    make_liga(font)
    make_dlig(font)
    make_figures(font)
    make_small_figures(font)
    make_marks(font)
    sets = make_sets(font)
    make_in_use(font)
    groups = make_charset(font, delta)
    make_languages(font, full, more, sgv)
    make_demo(font)
    make_signs(font)

    values = {
        "version": font.version, "glyphs": str(stats["glyphs"]), "chars": str(stats["chars"]),
        "languages": str(full), "languages-more": str(more),
        "sets": str(len(sets)),
    }
    if delta["new"] or delta["redrawn"] or not delta["prev"]:
        values.update({"since": delta["prev"] or "", "new-count": str(len(delta["new"])), "redrawn-count": str(len(delta["redrawn"]))})
    # a release with no glyph changes (2.006 only renumbered the sets) keeps the last "What's new" picture and counts
    keep = set() if "changes" in SAVED["_alt"] else {"pic-changes", "since", "new-count", "redrawn-count"}
    for name in SAVED["_alt"]:
        values[f"pic-{name}"] = "\n" + picture(name, ext="gif" if name in ("demo", "signs") else "png") + "\n"
    update_readme(values, keep)

    total = 0
    for k, v in sorted(SAVED.items()):
        if k.startswith("_"):
            continue
        total += v
        print(f"{v / 1024:8.1f} KB  {k}")
    print(f"{total / 1024:8.1f} KB  total ({font.name} {font.version}, {stats['glyphs']} glyphs, {stats['chars']} characters, "
          f"{full}+{more} languages, {len(delta['new'])} new and {len(delta['redrawn'])} redrawn since {delta['prev']})")


if __name__ == "__main__":
    main()

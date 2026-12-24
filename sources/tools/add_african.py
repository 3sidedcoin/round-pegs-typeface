"""Add the African Latin letters of 3.1 to the UFO: 14 pairs, the Cyrillic
palochka, their accents and their kerning.

    python3 -I sources/tools/add_african.py [3.0 font.ttf]

Run once, on a 3.0 UFO (it stops if the letters are already there).  The
kerning is inherited by shaping the nearest existing letters with the compiled
3.0 font, by default fonts/ttf/RoundPegs-Regular.ttf.
  * The drawings are in sources/svg/african, one per glyph name, on the cell
    grid with the baseline at y=20 (y=24 for the four letters in TALL); tails
    go below it.
  * Letters with the shape of an existing glyph share it: see SHARED.
  * Every drawn letter takes combining marks above, below and at the right
    edge.  The barred i drops its dot under a mark above.
  * Kerning: see FIRST and SECOND, HOOK and TAIL.
Rules in documentation/DESIGN.md.
"""
import re
import sys
from pathlib import Path

import numpy as np
import uharfbuzz as hb
import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_svg import SCALE, draw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UFO = ROOT / "RoundPegs-Regular.ufo"
SVG = ROOT / "svg" / "african"
CELL, CAP = 128, 640

DRAWN = "ƁƆƊƎƏƐƖƗƘƙƝƲƳƴɄɓɔɗəɛɨɩɲʉʋ"
TALL = "Ƙƙɓɗ"            # the hook rises 1 cell above the capitals
TAIL = "Ɲɲ"              # the hook hangs 2 cells to the left, under the letter before
HOOK = "ɗ"               # small letters tuck under the hook, as under the f's
SHARED = {"ǝ": "ə", "Ꞌ": "'", "ꞌ": "'"}
PALOCHKA = "Ӏӏ"          # the slim I
# the existing letter whose kerning a new letter takes when it comes first, and when it comes second
FIRST = dict(zip("ɔɛɲɓəʉƴƳƖɩʋƲ", "ocnbeuyYLlvV")) | {"ɗ": "f"}
SECOND = dict(zip("ɔɛɲəʉƴƳʋɩƲ", "oenauyYvrV"))

font = ufoLib2.Font.open(UFO)
cmap = {c: g.name for g in font for c in g.unicodes}
if ord(DRAWN[0]) in cmap:
    sys.exit("the African letters are already in the UFO")
name = {c: f"uni{ord(c):04X}" for c in DRAWN}
DOTLESS = "uni0268.dotless"


def bounds(glyph):
    pen = BoundsPen(font)
    font[glyph].draw(pen)
    return [round(v) for v in pen.bounds]


# --- outlines

for glyph_name, c in [(name[c], c) for c in DRAWN] + [(DOTLESS, "ɨ")]:
    svg = (SVG / f"{glyph_name}.svg").read_text()
    glyph = font.newGlyph(glyph_name)
    glyph.unicodes = [ord(c)] if glyph_name != DOTLESS else []
    glyph.width = round(float(re.search(r'<svg[^>]*\bwidth="([\d.]+)"', svg)[1]) * SCALE) + CELL
    draw(glyph, svg, 24 if c in TALL else 20)
    if c in TAIL:
        glyph.move((-2 * CELL, 0))
        glyph.width -= 2 * CELL
for c, like in SHARED.items():
    font[name.get(like) or cmap[ord(like)]].unicodes.append(ord(c))
font["I.ss05"].unicodes = [ord(c) for c in PALOCHKA]
new = [name[c] for c in DRAWN] + [DOTLESS]
font.glyphOrder = list(font.glyphOrder) + new


# --- classes, dotless barred i and anchors

fea = font.features.text


def replace(pattern, repl):
    global fea
    fea, n = re.subn(pattern, repl, fea, count=1, flags=re.S)
    if n != 1:
        sys.exit(f"features.fea: {pattern} not found")


def extend_class(cls, glyphs):
    replace(rf"(@{cls} = \[[^\]]*)\]", lambda m: m[1] + " " + " ".join(glyphs) + "]")


extend_class("LETTER", [name[c] for c in DRAWN if c.isupper()])  # the slim I inside a word of capitals
extend_class("DL_PRE", new)                                       # abbreviations form only at the start of a word
replace(r"(  sub j' @LC_TOPMARKS by uni0237;\n)", rf"\1  sub uni0268' @LC_TOPMARKS by {DOTLESS};\n")
replace(r"(  sub j' @LC_BELOWMARKS @LC_TOPMARKS by uni0237;\n)",
        rf"\1  sub uni0268' @LC_BELOWMARKS @LC_TOPMARKS by {DOTLESS};\n")
at = fea.index("GlyphClassDef [") + len("GlyphClassDef [")
fea = fea[:at] + " ".join(new) + " " + fea[at:]

anchors = {"lc_mark_top": [], "lc_mark_bottom": [], "lc_mark_right": [], "dot_below": [], "line_below": []}
for g in new:
    x0, y0, x1, y1 = bounds(g)
    x0 = max(x0, 0)                       # the body, without the tail of Ɲ ɲ
    mid = round((x0 + x1) / 2)
    foot = 0 if g in (name["Ɲ"], name["ɲ"]) else min(y0, 0)
    for lookup, x, y, cls in (("lc_mark_top", mid, y1 - CAP, "LC_TOP"), ("lc_mark_bottom", mid, foot, "LC_BOTTOM"),
                              ("lc_mark_right", x1, 0, "LC_RIGHT"), ("dot_below", mid, foot, "U_DOT"),
                              ("line_below", mid, foot, "U_LINE")):
        anchors[lookup].append(f"    pos base {g} <anchor {x} {y}> mark @{cls};\n")
for lookup, lines in anchors.items():
    replace(rf"  \}} {lookup};", lambda m, lines=lines: "".join(lines) + m[0])


# --- kerning

compiled = hb.Font(hb.Face(hb.Blob.from_file_path(
    sys.argv[1] if len(sys.argv) > 1 else str(ROOT.parent / "fonts/ttf/RoundPegs-Regular.ttf"))))
UNIT = 16  # font units per pixel in the touch test


def advance(a, b, kern):
    buf = hb.Buffer()
    buf.add_str(a[0] + b[0])
    buf.guess_segment_properties()
    features = {"kern": kern, "liga": False, "calt": False, "dlig": False}
    for i, (_, tags) in enumerate((a, b)):
        for tag in tags:
            features.setdefault(tag, []).append((i, i + 1, 1))
    hb.shape(compiled, buf, features)
    return sum(p.x_advance for p in buf.glyph_positions)


def raster(glyph):
    image = Image.new("L", (240, 200), 0)
    pen, rec = ImageDraw.Draw(image), DecomposingRecordingPen(font)
    font[glyph].draw(rec)
    points = []
    for op, args in rec.value:
        if op == "moveTo":
            points = [args[0]]
        elif op == "lineTo":
            points.append(args[0])
        elif op == "curveTo":
            p0, (p1, p2, p3) = points[-1], args
            for t in (.25, .5, .75, 1):
                points.append(tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i]
                                    + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i] for i in (0, 1)))
        else:
            pen.polygon([(48 + x / UNIT, 120 - y / UNIT) for x, y in points], fill=255)  # counters don't matter here
    return np.array(image) > 0


def grow(a, n=3):
    for _ in range(n):
        r = a.copy()
        r[1:] |= a[:-1]
        r[:-1] |= a[1:]
        a = r.copy()
        a[:, 1:] |= r[:, :-1]
        a[:, :-1] |= r[:, 1:]
    return a


def touches(a, b, kern):
    offset = round((font[a].width + kern) / UNIT)
    return bool((grown[a][:, offset:] & ink[b][:, :240 - offset]).any())


# (character, features that select its alternate, glyph)
existing = [(chr(u), (), g) for u, g in cmap.items()
            if (chr(u).isalpha() and (u < 0x250 or 0x1E00 <= u < 0x1F00)) or chr(u) in "’'\"“”‘.,;:!?-/\\0123456789()[]{}"]
existing += [(chr(u), (tag,), f"{g}.{tag}") for u, g in cmap.items()
             for tag in ("ss01", "ss02", "ss03", "ss04", "ss05", "ss07", "ss09", "ss10", "pnum") if u < 0x400 or u >= 0x1E00 if f"{g}.{tag}" in font]
existing.append(("1", ("ss02", "pnum"), "one.ss02.pnum"))
added = [(c, (), name[c]) for c in DRAWN]
ink = {g: raster(g) for _, _, g in existing + added}
grown = {g: grow(a) for g, a in ink.items()}

pairs, opened, inherited, tight = {}, {}, {}, 0
for a in existing + added:
    for b in existing + added:
        if a not in added and b not in added:
            continue
        left = (FIRST.get(a[0]), ()) if a in added else a[:2]
        right = (SECOND.get(b[0]), ()) if b in added else b[:2]
        kern = 0
        if left[0] and right[0] and not (a[0] in HOOK and right[0] in "fḟ"):
            if (left, right) not in inherited:
                inherited[left, right] = advance(left, right, True) - advance(left, right, False)
            kern = inherited[left, right]
        if a[0] in HOOK:
            kern = max(kern, -CELL)
        while kern < 0 and touches(a[2], b[2], kern):  # an inherited move that would touch is shortened or dropped
            kern = min(0, kern + (CELL if kern % CELL == 0 else CELL // 2))
            tight += 1
        if kern:
            pairs.setdefault(a[2], {}).setdefault(kern, []).append(b[2])
        elif b[0] in TAIL:                             # the tail meets a descender: open the pair until it is clear
            while touches(a[2], b[2], kern):
                kern += CELL
            if kern:
                opened.setdefault((kern, b[2]), []).append(a[2])
        elif touches(a[2], b[2], 0):
            print("touching:", a[2], b[2])


def rules(found):
    by_seconds = {}
    for first, by_value in found.items():
        for kern, seconds in by_value.items():
            by_seconds.setdefault((kern, tuple(seconds)), []).append(first)
    for (kern, seconds), firsts in by_seconds.items():
        firsts += ["f_f"] if "f" in firsts else []
        yield f"    enum pos [{' '.join(firsts)}] [{' '.join(seconds)}] {kern};"


kern_rules = list(rules(pairs))

# letters with a tone mark have no code point of their own, so the pairs whose mark would touch are put back here
MARKS_4 = "tildecomb uni0306 uni030B"                          # 4 cells wide
MARKS_3 = f"uni0302 uni0304 uni0308 uni030C uni030A {MARKS_4}"  # 3 cells or more
WIDER = {"ɔɛ": MARKS_3, "ɲəƴʋʉ": MARKS_4, "ɩ": f"gravecomb acutecomb uni0307 {MARKS_3}"}
put_back = []
for letters, marks in WIDER.items():
    by_seconds = {}
    for first, by_value in pairs.items():
        seconds = tuple(name[c] for c in letters if name[c] in by_value.get(-CELL, ()))
        if seconds:
            by_seconds.setdefault(seconds, []).append(first)
    for seconds, firsts in by_seconds.items():
        firsts += ["f_f"] if "f" in firsts else []
        put_back.append(f"    pos [{' '.join(firsts)}]' {CELL} [{' '.join(seconds)}] [{marks}];")
fea += "\n".join([
    "", "# --- African Latin (generated by sources/tools/add_african.py) ---",
    "# each letter follows the rule of the nearest existing letter, less the pairs that would touch",
    "feature kern {", "  lookup afr_kern {", *kern_rules, "  } afr_kern;",
    "  # the tail of Ɲ ɲ hangs under the letter before: open the pair after a descender",
    "  lookup afr_tail {", "    lookupflag IgnoreMarks;",
    *(f"    enum pos [{' '.join(firsts)}] {second} {kern};" for (kern, second), firsts in opened.items()),
    "  } afr_tail;",
    "  # takes back the move where a mark on the second letter would touch",
    "  lookup afr_marked {", "    lookupflag 0;", *put_back, "  } afr_marked;",
    "  # a 4-cell mark is wider than ɩ: half a cell more on each side",
    "  lookup afr_wide {", "    pos uni0269' <64 0 128 0> [tildecomb uni0306 uni030B];", "  } afr_wide;",
    "} kern;", "# --- end African Latin ---", ""])
font.features.text = fea
font.info.versionMajor, font.info.versionMinor = 3, 100
font.save(UFO, overwrite=True)
print(f"{len(new)} glyphs, {len(DRAWN) + len(SHARED) + len(PALOCHKA)} characters, {len(kern_rules)} kerning rules, "
      f"{tight} moves shortened, {sum(map(len, opened.values()))} pairs opened")

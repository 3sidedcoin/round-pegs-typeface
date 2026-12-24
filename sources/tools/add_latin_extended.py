"""Add the extended Latin of 2.007 to the UFO: 128 accented letters built from
the existing letters and marks, and the new ring.

    python3 -I sources/tools/add_latin_extended.py [2.006 font.ttf]

Run once, on a 2.006 UFO (it stops if the letters are already there).  The
kerning is inherited by shaping the nearest existing letters with the compiled
2.006 font, by default fonts/ttf/RoundPegs-Regular.ttf.  The script
  * redraws the ring (Å å Ů ů, the spacing and the combining ring) as the
    degree sign, 1 cell above the letter,
  * builds each letter as a component of its base plus the marks that the
    capitals already use: centred on the letter, 1 cell clear of it.  On the
    very narrow or lopsided letters the mark goes to an edge instead: see PLACE,
  * builds the ss01, ss03, ss04, ss05, ss09 and ss10 forms of the new letters,
  * adds the combining dot below (U+0323) and line below (U+0331), their
    anchors on every letter, and anchors for a second mark on the new letters,
  * gives every new letter the kerning of its base, less the pairs in which
    its mark would touch the neighbour.
Rules in documentation/DESIGN.md.
"""
import re
import sys
import unicodedata as ud
from pathlib import Path

import numpy as np
import uharfbuzz as hb
import ufoLib2
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
UFO = ROOT / "RoundPegs-Regular.ufo"
CELL, CAP = 128, 640

LETTERS = (
    "ḂḃḊḋḞḟḢḣṀṁṄṅṖṗṘṙṠṡṪṫẆẇẊẋẎẏẛẠạḄḅḌ"
    "ḍẸẹḤḥỊịḲḳḶḷṂṃṆṇỌọṚṛṢṣṬṭỤụṾṿẈẉỴỵẒ"
    "ẓẬậẶặỆệḸḹỘộṜṝṨṩḆḇḎḏẖḴḵḺḻṈṉṞṟṮṯẔẕ"
    "ḰḱḾḿṔṕǼǽḠḡǢǣḦḧẗẌẍḐḑḨḩṼṽỸỹǰẘẙẐẑḪḫ"
)

DOT_ABOVE, RING, DOT_BELOW, CEDILLA, LINE_BELOW, BREVE_BELOW = 0x307, 0x30A, 0x323, 0x327, 0x331, 0x32E
BELOW = (DOT_BELOW, 0x326, CEDILLA, 0x328, BREVE_BELOW, LINE_BELOW)
ALTERNATES = {"ss01": "R", "ss03": "B", "ss04": "P", "ss09": "K", "ss10": "CEFJLNOUXY"}
# left edge of a mark that is not centred: the dot goes under the stem of r, the foot of t and the
# tail of y, and over the hook of f.  Marks on l and long s snap right to the next whole cell (below).
PLACE = {("r", DOT_BELOW): 0, ("t", DOT_BELOW): 2 * CELL, ("y", DOT_BELOW): CELL, ("f", DOT_ABOVE): 2 * CELL}
# existing letters whose mark is as wide and as high as the new one, for the kerning; otherwise the bare base
KERN_LIKE = dict(zip("ṅṙṡẇẏẙỹẑḡậặệộṝṩ", "ńŕšŵÿÿÿžĝâăêôřš"))
# the new ring would sit on the Y's arm, so Yů and Yẘ keep the 1-cell gap
Y_CAPS, RING_AFTER_Y = set("YÝŶŸȲỲẎỴỸ"), "ůẘ"

font = ufoLib2.Font.open(UFO)
cmap = {c: g.name for g in font for c in g.unicodes}
if ord(LETTERS[0]) in cmap:
    sys.exit("the extended Latin letters are already in the UFO")


# --- outlines

def contours(name, decompose=True):
    """[(xmin, ymin, xmax, ymax, pen operations)] for each contour (points, not curve extremes)."""
    class Pen(DecomposingRecordingPen):
        def addComponent(self, *args, **kwargs):
            if decompose:
                super().addComponent(*args, **kwargs)
    pen = Pen(font)
    font[name].draw(pen)
    out, ops = [], []
    for op in pen.value:
        ops.append(op)
        if op[0] == "closePath":
            points = [p for _, args in ops for p in args]
            xs, ys = [p[0] for p in points], [p[1] for p in points]
            out.append((min(xs), min(ys), max(xs), max(ys), ops))
            ops = []
    return out


def box(cs):
    return min(c[0] for c in cs), min(c[1] for c in cs), max(c[2] for c in cs), max(c[3] for c in cs)


def draw(pen, cs, dx, dy):
    moved = TransformPen(pen, (1, 0, 0, 1, dx, dy))
    for c in cs:
        for op, args in c[4]:
            getattr(moved, op)(*args)


def mark_of(capital):
    """The mark above an existing accented capital."""
    return [c for c in contours(cmap[ord(capital)]) if c[1] >= CAP + CELL]


MARKS = {DOT_ABOVE: mark_of("Ċ"), 0x304: mark_of("Ā"), 0x301: mark_of("É"), 0x308: mark_of("Ä"),
         0x302: mark_of("Ĥ"), 0x306: mark_of("Ğ"), 0x303: mark_of("Ñ"), 0x30C: mark_of("Č"),
         RING: contours("degree")}
MARKS_BELOW = {DOT_BELOW: MARKS[DOT_ABOVE], LINE_BELOW: MARKS[0x304], BREVE_BELOW: MARKS[0x306]}
CEDILLA_FROM = {"D": "Scedilla", "H": "uni0145", "h": "uni0146", "d": "ccedilla"}


def decompose(char):
    d = ud.normalize("NFD", char)
    return d[0], [ord(m) for m in d[1:]]


def build(char, name, base_glyph=None):
    base, marks = decompose(char)
    if not base_glyph:
        dotless = {"i": "dotlessi", "j": "uni0237"} if any(m in MARKS for m in marks) else {}
        base_glyph = dotless.get(base, cmap[ord(base)])
    bx = box(contours(base_glyph))
    centre = (bx[0] + bx[2]) / 2
    if base == "j":  # centred on the stem, as the circumflex of ĵ is
        hat = box([c for c in contours(cmap[ord("ĵ")]) if c[1] >= 4 * CELL])
        centre = (hat[0] + hat[2]) / 2
    placed, left, right = [], bx[0], bx[2]
    for m in marks:
        if m == CEDILLA:
            placed.append((contours(CEDILLA_FROM[base], decompose=False), 0, 0))
            continue
        mark = MARKS.get(m) or MARKS_BELOW[m]
        mb = box(mark)
        if m in MARKS:
            dy = bx[3] + CELL - mb[1]
        else:
            dy = (bx[1] if (base, m) == ("y", DOT_BELOW) else 0) - CELL - mb[3]
        x = PLACE.get((base, m), centre - (mb[2] - mb[0]) / 2)
        if base in "lſ":
            x = -(-x // CELL) * CELL
        placed.append((mark, x - mb[0], dy))
        left, right = min(left, x), max(right, x + mb[2] - mb[0])
    shift = -left if left < 0 and CEDILLA not in marks else 0
    glyph = font.newGlyph(name)
    glyph.width = int(font[base_glyph].width + shift + max(0, right - bx[2]))
    pen = glyph.getPen()
    pen.addComponent(base_glyph, (1, 0, 0, 1, int(shift), 0))
    for mark, dx, dy in placed:
        draw(pen, mark, dx + shift, dy)


def redraw_ring(name, base=None):
    """Swap the solid ring for the degree sign, on a base letter or alone."""
    glyph = font[name]
    bx = box(contours(base or name))
    bottom = bx[3] + CELL if base else bx[1]
    glyph.clearContours()
    glyph.clearComponents()
    pen = glyph.getPen()
    if base:
        pen.addComponent(base, (1, 0, 0, 1, 0, 0))
    rb = box(MARKS[RING])
    draw(pen, MARKS[RING], (bx[0] + bx[2]) / 2 - (rb[0] + rb[2]) / 2, bottom - rb[1])


for name, base in (("Aring", "A"), ("aring", "a"), ("Uring", "U"), ("uring", "u"),
                   ("Uring.ss10", "U.ss10"), ("ring", None), ("uni030A", None)):
    redraw_ring(name, base)

names = {c: f"uni{ord(c):04X}" for c in LETTERS}
for c in LETTERS:
    build(c, names[c])
    font[names[c]].unicodes = [ord(c)]
alternates = [("Ị", "ss05", "uni1ECA.ss05")]  # (letter, set, glyph)
build("Ị", "uni1ECA.ss05", "I.ss05")
for tag, bases in ALTERNATES.items():
    for c in LETTERS:
        base = decompose(c)[0]
        if base in bases:
            alternates.append((c, tag, f"{names[c]}.{tag}"))
            build(c, f"{names[c]}.{tag}", f"{base}.{tag}")
for name, m in (("uni0323", DOT_BELOW), ("uni0331", LINE_BELOW)):
    glyph = font.newGlyph(name)
    glyph.unicodes, glyph.width = [m], 0
    mb = box(MARKS_BELOW[m])
    draw(glyph.getPen(), MARKS_BELOW[m], 2 * CELL - (mb[0] + mb[2]) / 2, -CELL - mb[3])
new_glyphs = list(names.values()) + [g for _, _, g in alternates]
font.glyphOrder = list(font.glyphOrder) + new_glyphs + ["uni0323", "uni0331"]


# --- features

fea = font.features.text


def replace(pattern, repl):
    global fea
    fea, n = re.subn(pattern, repl, fea, count=1, flags=re.S)
    if n != 1:
        sys.exit(f"features.fea: {pattern} not found")


def extend_class(name, glyphs):
    replace(rf"(@{name} = \[[^\]]*)\]", lambda m: m[1] + " " + " ".join(glyphs) + "]")


alt_names = [g for _, _, g in alternates]
extend_class("LETTER", [names[c] for c in LETTERS if c.isupper()] + alt_names)
extend_class("DL_PRE", new_glyphs)
extend_class("LC_BELOWMARKS", ["uni0323", "uni0331"])
replace(r"(  sub @LETTER Idotaccent' @LETTER by Idotaccent\.ss05;\n)",
        r"\1  sub @LETTER uni1ECA' @LETTER by uni1ECA.ss05;\n")
replace(r"(  sub iogonek' @LC_TOPMARKS by dotlessi uni0328;\n)",
        r"\1  sub uni1ECB' @LC_TOPMARKS by dotlessi uni0323;\n")
for tag in ["ss05", *ALTERNATES]:
    subs = "".join(f"  sub {names[c]} by {g};\n" for c, t, g in alternates if t == tag)
    replace(rf"(feature {tag} \{{.*?)(\}} {tag};)", lambda m: m[1] + subs + m[2])
at = fea.index("GlyphClassDef [") + len("GlyphClassDef [")
marks_at = fea.index("[gravecomb", at) + 1
fea = fea[:at] + " ".join(new_glyphs) + " " + fea[at:marks_at] + "uni0323 uni0331 " + fea[marks_at:]

# a second mark above the new letters (Yoruba ẹ́ ọ̀)
upper, lower = [], []
for c, g in [(c, names[c]) for c in LETTERS] + [(c, g) for c, _, g in alternates]:
    component = font[g].components[0]
    bx = box(contours(component.baseGlyph))
    anchor = f"<anchor {(bx[0] + bx[2]) / 2 + component.transformation[4]:g} {box(contours(g))[3] - CAP:g}>"
    if c.isupper():
        upper.append(f"  pos base {g} {anchor} mark @TOP;\n")
    elif decompose(c)[0] != "i":
        lower.append(f"    pos base {g} {anchor} mark @LC_TOP;\n")
replace(r"\} mark;", lambda m: "".join(upper) + m[0])
replace(r"  \} lc_mark_top;", lambda m: "".join(lower) + m[0])

# dot and line below on every letter that has nothing below it yet; under a tail the dot follows the tail
dots, lines = [], []
encoded = [(chr(u), g.name) for g in font for u in g.unicodes if chr(u).isalpha() and (u < 0x250 or 0x1E00 <= u < 0x1F00)]
for c, g in encoded + [(c, g) for c, _, g in alternates] + [("\u25CC", "uni25CC")]:
    feet = [k for k in contours(g) if k[1] <= 0 or g == "uni25CC"]
    if not feet or any(m in BELOW for m in decompose(c)[1]):
        continue
    bx = box(feet)
    bottom = min(0, bx[1])
    dot_x = line_x = (bx[0] + bx[2]) / 2
    if bottom <= -CELL:
        tail = [p[0] for k in feet for _, args in k[4] for p in args if p[1] <= bottom + 1]
        dot_x = round((min(tail) + max(tail)) / 2 / 64) * 64
    dots.append(f"    pos base {g} <anchor {dot_x:g} {bottom:g}> mark @U_DOT;\n")
    lines.append(f"    pos base {g} <anchor {line_x:g} {bottom:g}> mark @U_LINE;\n")


# --- kerning

compiled = hb.Font(hb.Face(hb.Blob.from_file_path(
    sys.argv[1] if len(sys.argv) > 1 else str(ROOT.parent / "fonts/ttf/RoundPegs-Regular.ttf"))))
like = lambda c: KERN_LIKE.get(c, decompose(c)[0]) if c in names else c  # noqa: E731


def advance(a, b, kern):
    buf = hb.Buffer()
    buf.add_str(like(a[0]) + like(b[0]))
    buf.guess_segment_properties()
    features = {"kern": kern, "liga": False, "calt": False, "dlig": False}
    for i, (_, tag, _) in enumerate((a, b)):
        if tag:
            features.setdefault(tag, []).append((i, i + 1, 1))
    hb.shape(compiled, buf, features)
    return sum(p.x_advance for p in buf.glyph_positions)


UNIT = 16  # font units per pixel in the touch test


def raster(name, marks_only=False):
    """Ink of a glyph; marks_only leaves out the base letter (the component) of a new glyph."""
    image = Image.new("L", (240, 200), 0)
    pen = ImageDraw.Draw(image)
    for c in contours(name, decompose=not marks_only):
        points = []
        for op, args in c[4]:
            if op in ("moveTo", "lineTo"):
                points.append(args[0])
            elif op == "curveTo":
                p0, (p1, p2, p3) = points[-1], args
                for t in (.25, .5, .75, 1):
                    points.append(tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i]
                                        + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i] for i in (0, 1)))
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


def mark_touches(a, b, kern):
    """True if the mark of a new letter meets the neighbour (the letters themselves may meet at gap 0)."""
    offset = round((font[a].width + kern) / UNIT)
    return any(bool((left[:, offset:] & right[:, :240 - offset]).any())
               for left, right in ((grown_marks.get(a), ink[b]), (grown[a], ink_marks.get(b)))
               if left is not None and right is not None)


def nearest(x):
    if x not in added:
        return x
    c = like(x[0])
    return c, x[1], cmap[ord(c)] + (f".{x[1]}" if x[1] else "")


existing = [(chr(u), None, g) for u, g in cmap.items()
            if (chr(u).isalpha() and u < 0x250) or chr(u) in "’'\"“”‘.,;:!?-/\\0123456789()"]
existing += [(chr(u), t, f"{g}.{t}") for u, g in cmap.items() for t in ALTERNATES
             if chr(u).isalpha() and f"{g}.{t}" in font]
added = [(c, None, names[c]) for c in LETTERS] + alternates
everything = existing + added
added = set(added)
ink = {g: raster(g) for g in {x[2] for x in everything} | {nearest(x)[2] for x in everything}}
grown = {g: grow(a) for g, a in ink.items()}
ink_marks = {x[2]: raster(x[2], marks_only=True) for x in added}
grown_marks = {g: grow(a) for g, a in ink_marks.items()}

inherited, pairs, held, touching = {}, {}, 0, []
for a in everything:
    for b in everything:
        if a not in added and b not in added:
            continue
        near = nearest(a), nearest(b)
        if near not in inherited:
            inherited[near] = advance(a, b, True) - advance(a, b, False)
        kern = inherited[near]
        if a[0] in Y_CAPS and not a[1] and b[0] in RING_AFTER_Y:
            kern = 0
        base_touches = touches(near[0][2], near[1][2], kern)
        if kern and (mark_touches(a[2], b[2], kern) or (touches(a[2], b[2], kern) and not base_touches)):
            held += 1
            kern = 0
            base_touches = touches(near[0][2], near[1][2], 0)
        if touches(a[2], b[2], kern):
            if kern == 0 and a[0] in "ąęįųĄĘĮŲ":
                kern = CELL // 2
            elif not base_touches:
                touching.append((a[2], b[2]))
        if kern:
            pairs.setdefault(a[2], {}).setdefault(kern, []).append(b[2])
rules = {}
for a, by_value in pairs.items():
    for kern, seconds in by_value.items():
        rules.setdefault((kern, tuple(seconds)), []).append(a)

block = ["", "# --- extended Latin (generated by sources/tools/add_latin_extended.py) ---",
         "# a combining dot or line below, on any letter",
         "markClass uni0323 <anchor 256 0> @U_DOT;", "markClass uni0331 <anchor 256 0> @U_LINE;",
         "feature mark {", "  lookup dot_below {", "".join(dots) + "  } dot_below;",
         "  lookup line_below {", "".join(lines) + "  } line_below;", "} mark;", "",
         "# kerning inherited from the base letters, less the pairs whose marks would touch",
         "feature kern {", "  lookup ext_kern {"]
block += [f"    enum pos [{' '.join(firsts)}] [{' '.join(seconds)}] {kern};"
          for (kern, seconds), firsts in rules.items()]
block += ["    # takes back the -128 of lc_kern: the ring would sit on the Y's arm",
          "    enum pos [Y Yacute Ycircumflex Ydieresis uni0232 Ygrave] uring 128;",
          "  } ext_kern;", "} kern;", "# --- end extended Latin ---", ""]
font.features.text = fea + "\n".join(block)

font.info.openTypeOS2WinDescent = 4 * CELL  # the dot under ỵ
font.save(UFO, overwrite=True)
print(f"{len(LETTERS)} letters, {len(alternates)} alternates, {len(rules)} kerning rules, "
      f"{held} pairs held back, {len(touching)} new touching pairs {touching[:10]}")

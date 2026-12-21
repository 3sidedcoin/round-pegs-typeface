"""Import drawn SVG glyphs into the UFO source.

Each SVG is drawn on the 4-units-per-cell grid with its viewBox top at the top
of a 5-cell (20-unit) frame and the bottom on the baseline.  One SVG unit is 32
font units (cell = 128 = 1/8 em), and the advance is the drawn width plus one
cell of right sidebearing, like the Latin digits.

    python3 -I sources/tools/import_svg.py [--top N] NAME[=GLYPH]:U+XXXX[:after] ...

NAME is the SVG basename in sources/svg (also the glyph name, unless =GLYPH
gives another, e.g. ampersand-alt=ampersand.ss13), U+XXXX its code point (or -
for an unencoded alternate), and the optional third part a glyph to insert it
after in the glyph order (defaults to the end).  An existing glyph of that name
is replaced.

--top N sets the SVG units from the top of the drawing to the baseline for the
names after it.  The default is 20 (5-cell caps on the baseline); use 24 for a
7-cell drawing that rises 1 cell above the caps and drops 1 below the baseline,
like the dagger, the brackets and the bar.
"""
import re
import sys
from pathlib import Path

import ufoLib2
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).resolve().parents[1]
UFO = ROOT / "RoundPegs-Regular.ufo"
SVG = ROOT / "svg"
SCALE = 32
FRAME = 20  # SVG units from the top of the frame to the baseline
CELL = 4 * SCALE


def contours(svg_text, top=FRAME):
    """Yield each closed contour of every path, scaled and flipped to font units."""
    for d in re.findall(r'\sd="([^"]+)"', svg_text):
        rec = RecordingPen()
        tpen = TransformPen(RoundingPen(rec), (SCALE, 0, 0, -SCALE, 0, top * SCALE))
        parse_path(d, tpen)
        cur = []
        for op, args in rec.value:
            cur.append((op, args))
            if op in ("closePath", "endPath"):
                yield cur
                cur = []


def clean(contour, tol=2):
    """Drop segments that collapse to (nearly) a point after scaling.

    Exported SVGs often carry sub-unit join artefacts (e.g. 4 -> 4.00046 -> 4.00098)
    that become 1-unit wiggles in font units."""
    near = lambda p, q: abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol
    out, last = [], None
    for op, args in contour:
        if op == "moveTo":
            last = args[0]
        elif op in ("lineTo", "curveTo", "qCurveTo"):
            if all(near(p, last) for p in args):
                continue
            last = args[-1]
        out.append((op, args))
    # a closing lineTo back to the start is implied by closePath
    if len(out) > 2 and out[-2][0] == "lineTo" and out[-2][1][0] == out[0][1][0]:
        del out[-2]
    return out


def area(contour):
    pen = AreaPen()
    for op, args in contour:
        getattr(pen, op)(*args)
    return pen.value


def draw(glyph, svg_text, top=FRAME):
    cs = [clean(c) for c in contours(svg_text, top)]
    pen = glyph.getPen()
    for c in cs:
        # the UFO keeps TrueType direction: outer contours clockwise (negative
        # area), counters anticlockwise.  A contour inside an odd number of larger
        # contours is a counter (several letters in one drawing each have their own).
        depth = sum(1 for o in cs if o is not c and abs(area(o)) > abs(area(c)) and _inside(c, o))
        want_negative = depth % 2 == 0
        is_negative = area(c) < 0
        target = ReverseContourPen(pen) if want_negative != is_negative else pen
        for op, args in c:
            getattr(target, op)(*args)


def _inside(c, outer):
    from fontTools.pens.boundsPen import BoundsPen
    def bounds(cc):
        b = BoundsPen(None)
        for op, args in cc:
            getattr(b, op)(*args)
        return b.bounds
    x0, y0, x1, y1 = bounds(c)
    X0, Y0, X1, Y1 = bounds(outer)
    return X0 <= x0 and Y0 <= y0 and x1 <= X1 and y1 <= Y1


def main(specs):
    font = ufoLib2.Font.open(UFO)
    order = list(font.lib.get("public.glyphOrder", list(font.keys())))
    top = FRAME
    specs = iter(specs)
    for spec in specs:
        if spec == "--top":
            top = float(next(specs))
            continue
        parts = spec.split(":")
        svgname, _, name = parts[0].partition("=")
        name = name or svgname
        cp = None if parts[1] == "-" else int(parts[1].removeprefix("U+"), 16)
        after = parts[2] if len(parts) > 2 else None
        text = (SVG / f"{svgname}.svg").read_text()
        width = float(re.search(r'<svg[^>]*\bwidth="([\d.]+)"', text).group(1))
        if name in font:
            del font[name]
        g = font.newGlyph(name)
        g.unicodes = [cp] if cp is not None else []
        g.width = round(width * SCALE) + CELL
        draw(g, text, top)
        if name in order:
            order.remove(name)
        if after and after in order:
            order.insert(order.index(after) + 1, name)
        else:
            order.append(name)
        code = f"U+{cp:04X}" if cp is not None else "unencoded"
        print(f"{name} {code} advance {g.width}, {len(g.contours)} contours")
    font.lib["public.glyphOrder"] = order
    font.save()


if __name__ == "__main__":
    main(sys.argv[1:])

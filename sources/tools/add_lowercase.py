"""Add the lowercase (2.000) to the UFO: a-z from sources/svg/lowercase, the
dotless i and j, and the accented lowercase built from them.

    python3 -I sources/tools/add_lowercase.py              # glyphs and features
    python3 -I sources/tools/add_lowercase.py --features   # features.fea only

Until 2.000 every lowercase code point pointed at its capital.  This script
  * imports a-z (one SVG per letter; 3-cell x-height, 5-cell ascenders,
    2-cell descenders; an SVG taller than 20 units has its baseline 28 units
    from the top, otherwise on the bottom edge),
  * makes dotlessi (U+0131) and uni0237 (U+0237) by dropping the dot,
  * builds every accented lowercase whose capital is accented: a component of
    the lowercase base plus the capital's mark.  A mark above keeps the gap it
    has on the capital (so it drops 2 cells on x-height letters, 1 on the
    4-cell a, none on ascenders); a mark below keeps its place (an ogonek
    stays at the right edge); the g cedilla takes a turned comma above.  If a
    mark is wider than its letter, the glyph widens to fit (i),
  * moves those code points off the capitals.  Lowercase letters that need
    their own drawing (ß æ œ ø ð þ ł đ ħ ŧ ŋ ĳ ŀ ʒ ǥ ...) stay on the capital
    shapes for now.
Run it once on a 1.108 UFO; running it again rebuilds the same glyphs.
"""
import re
import sys
import unicodedata as ud
from pathlib import Path

import pathops
import ufoLib2
from fontTools.agl import UV2AGL
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_svg as I  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UFO = ROOT / "RoundPegs-Regular.ufo"
SVG = ROOT / "svg" / "lowercase"
CAP, XH, CELL = 640, 384, 128


def gname(cp):
    return UV2AGL.get(cp, "uni%04X" % cp)


def path_of(font, glyph):
    rec = DecomposingRecordingPen(font)
    glyph.draw(rec)
    p = pathops.Path()
    rec.replay(p.getPen())
    p.simplify(fix_winding=True)
    return p


def contours_of(path):
    rec = RecordingPen()
    path.draw(rec)
    out, cur = [], None
    for op, args in rec.value:
        if op == "moveTo":
            cur = pathops.Path()
            pen = cur.getPen()
        getattr(pen, op)(*args)
        if op in ("closePath", "endPath"):
            out.append(cur)
    return out


def area(p):
    from fontTools.pens.areaPen import AreaPen
    a = AreaPen()
    p.draw(a)
    return abs(a.value)


def moved(p, a, b, c, d, e, f):
    q = pathops.Path()
    p.draw(TransformPen(q.getPen(), (a, b, c, d, e, f)))
    q.simplify(fix_winding=True)
    return q


def snap(x):
    return round(x / 64) * 64


def box(y0, y1):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((-2000, y0)); pen.lineTo((3000, y0)); pen.lineTo((3000, y1)); pen.lineTo((-2000, y1))
    pen.closePath()
    return p


def draw_union(glyph, svg_text, top):
    """Draw the SVG as the union of its <path> elements (each filled nonzero, as in the SVG).
    The plain importer treats any contour inside the outline as a counter, which turned the
    small fillet stars of s into holes."""
    from fontTools.pens.recordingPen import RecordingPen as _RP
    from fontTools.pens.roundingPen import RoundingPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    from fontTools.pens.areaPen import AreaPen
    from fontTools.svgLib.path import parse_path
    total = pathops.Path()
    for d in re.findall(r'\sd="([^"]+)"', svg_text):
        one = pathops.Path(fillType=pathops.FillType.WINDING)
        parse_path(d, TransformPen(one.getPen(), (I.SCALE, 0, 0, -I.SCALE, 0, top * I.SCALE)))
        one.simplify()
        total = pathops.op(total, one, pathops.PathOp.UNION)
    rec = _RP()
    total.draw(RoundingPen(rec))
    area = AreaPen()
    rec.replay(area)
    pen = glyph.getPen()
    # UFO keeps TrueType direction: the outline as a whole runs clockwise (negative area)
    rec.replay(ReverseContourPen(pen) if area.value > 0 else pen)


def main():
    font = ufoLib2.Font.open(UFO)
    order = list(font.lib.get("public.glyphOrder", list(font.keys())))
    cmap = {u: g.name for g in font for u in g.unicodes}

    def place(name, after):
        if name in order:
            order.remove(name)
        order.insert(order.index(after) + 1, name) if after in order else order.append(name)

    def take(cp, name):
        """map cp to glyph name, removing it from whatever glyph had it"""
        old = cmap.get(cp)
        if old and old != name:
            font[old].unicodes = [u for u in font[old].unicodes if u != cp]
        if cp not in font[name].unicodes:
            font[name].unicodes = font[name].unicodes + [cp]
        cmap[cp] = name

    # 1. a-z
    prev = "Z"
    for ch in "abcdefghijklmnopqrstuvwxyz":
        text = (SVG / f"{ch}.svg").read_text()
        w = float(re.search(r'<svg[^>]*\bwidth="([\d.]+)"', text).group(1))
        h = float(re.search(r'<svg[^>]*\bheight="([\d.]+)"', text).group(1))
        if ch in font:
            del font[ch]
        g = font.newGlyph(ch)
        g.width = round(w * I.SCALE) + I.CELL
        # several <path>s (a letter plus fillet stars) are unioned; a single path keeps the plain importer
        (draw_union if text.count('<path') > 1 else I.draw)(g, text, 28 if h > 20 else h)
        take(ord(ch), ch)
        place(ch, prev)
        prev = ch

    # 1b. letters beyond a-z, drawn 2026-12-16 (file name = glyph name)
    for ch in "æœþłđħŧŋĳŀʒǥðøßſ":
        cp = ord(ch); name = gname(cp)
        text = (SVG / f"{name}.svg").read_text()
        w = float(re.search(r'<svg[^>]*\bwidth="([\d.]+)"', text).group(1))
        h = float(re.search(r'<svg[^>]*\bheight="([\d.]+)"', text).group(1))
        if name in font:
            del font[name]
        g = font.newGlyph(name)
        g.width = round(w * I.SCALE) + I.CELL
        draw_union(g, text, {36: 28, 28: 20}.get(int(h), h))
        take(cp, name)
        place(name, prev)
        prev = name

    # 2. dotless i and j: the same drawing without the contour above the x-height
    for src, cp in (("i", 0x0131), ("j", 0x0237)):
        name = gname(cp)
        if name in font:
            del font[name]
        g = font.newGlyph(name)
        g.width = font[src].width
        pen = g.getPointPen()
        for c in font[src].contours:
            if max(p.y for p in c.points) <= XH + 1:
                c.drawPoints(pen)
        take(cp, name)
        place(name, "z" if src == "i" else gname(0x0131))

    # 3. accented lowercase
    made, left = [], []
    last = gname(0x0237)
    for cp in sorted(cmap):
        ch = chr(cp)
        if ud.category(ch) != "Ll" or len(ch.upper()) != 1 or cp < 0x80:
            continue
        up = ord(ch.upper())
        if up == cp or cmap.get(up) != cmap.get(cp):
            continue  # already has its own glyph
        nfd = ud.normalize("NFD", ch)
        if len(nfd) < 2 or nfd[0] not in "abcdefghijklmnopqrstuvwxyzʒø":
            left.append(ch)
            continue
        base, marks = nfd[0], nfd[1:]
        above = any(ud.combining(m) == 230 for m in marks)
        basename = {"i": gname(0x0131), "j": gname(0x0237)}.get(base, base) if above else base
        if not base.isascii():
            basename = gname(ord(base))
        capG, capB = font[cmap[up]], font[cmap[ord(base.upper())]]
        lb = path_of(font, font[basename]).bounds
        cb = path_of(font, capB).bounds
        lcx, ccx = (lb[0] + lb[2]) / 2, (cb[0] + cb[2]) / 2
        capP = path_of(font, capG)
        tops = [q for q in contours_of(capP) if q.bounds[1] >= CAP + 60]
        low = pathops.op(pathops.op(capP, path_of(font, capB), pathops.PathOp.DIFFERENCE),
                         box(-2000, 64), pathops.PathOp.INTERSECTION)
        mark = pathops.Path()
        for q in tops:
            mark = pathops.op(mark, moved(q, 1, 0, 0, 1, snap(lcx - ccx), lb[3] - cb[3]), pathops.PathOp.UNION)
        for q in contours_of(low):
            if area(q) < 300:
                continue
            qb = q.bounds
            if base == "g":  # turned comma above
                q2 = moved(q, -1, 0, 0, -1, 0, 0)
                b2 = q2.bounds
                q2 = moved(q2, 1, 0, 0, 1, snap(lcx - (b2[0] + b2[2]) / 2), XH + CELL - b2[1])
            elif "̨" in marks:
                q2 = moved(q, 1, 0, 0, 1, lb[2] - cb[2], 0)
            else:
                q2 = moved(q, 1, 0, 0, 1, snap(lcx - ccx), 0)
            mark = pathops.op(mark, q2, pathops.PathOp.UNION)
        # the base letter itself must not be part of the mark
        mark = pathops.op(mark, path_of(font, font[basename]), pathops.PathOp.DIFFERENCE)
        mb = mark.bounds
        shift = -mb[0] if mb[0] < 0 else 0
        name = gname(cp)
        if name in font:
            del font[name]
        g = font.newGlyph(name)
        g.components.append(ufoLib2.objects.Component(baseGlyph=basename, transformation=(1, 0, 0, 1, shift, 0)))
        mark.draw(TransformPen(g.getPen(), (1, 0, 0, 1, shift, 0)))
        g.width = max(font[base if base.isascii() else gname(ord(base))].width, int(max(lb[2], mb[2]) + shift) + CELL)
        take(cp, name)
        place(name, last)
        last = name
        made.append(ch)
    # ď ľ ť take the slanted wedge (caron.alt, as on Ľ) beside the ascender, 1 cell clear of the
    # stem (of the crossbar on t), instead of a caron above (2026-12-17)
    for cp, base, x in ((0x010F, "d", 640), (0x013E, "l", 256), (0x0165, "t", 512)):
        g = font[gname(cp)]
        g.clearContours(); g.clearComponents()
        g.components.append(ufoLib2.objects.Component(baseGlyph=base))
        g.components.append(ufoLib2.objects.Component(baseGlyph="caron.alt", transformation=(1, 0, 0, 1, x, 0)))
        g.width = max(font[base].width, x + 2 * CELL + CELL)
    font.lib["public.glyphOrder"] = order
    font.save()
    print(f"a-z, dotless i/j and {len(made)} accented: {''.join(made)}")
    print(f"still on the capital shapes: {''.join(left)}")




# ---------------------------------------------------------------------------
# features: written between these markers in features.fea, so a rerun replaces them
BEGIN = "# --- lowercase (generated by sources/tools/add_lowercase.py) ---"
END = "# --- end lowercase ---"
TOPMARKS = {"gravecomb": 256, "acutecomb": 256, "uni0302": 192, "tildecomb": 256, "uni0308": 192,
            "uni0304": 256, "uni0306": 256, "uni0307": 256, "uni030B": 320, "uni030C": 256, "uni030A": 256}
BOTTOMMARKS = {"uni0326": 320, "uni0327": 320}
XH_LETTERS = "acegmnopqrsuvwxyz" + "æœøŋʒǥ"  # drawn extras with an x-height body (2026-12-16)


def features():
    font = ufoLib2.Font.open(UFO)
    cmap = {u: g.name for g in font for u in g.unicodes}
    bases = list("abcdefghijklmnopqrstuvwxyz") + [gname(0x0131), gname(0x0237)]
    band = box(512, 700)

    def fam(letters):
        """the letters plus their accented forms, leaving out any whose mark would touch
        a capital's arm at gap 0 (ink in the arm row within half a cell of the left edge)"""
        out, skipped = [], []
        for cp, name in sorted(cmap.items()):
            ch = chr(cp)
            if ud.category(ch) != "Ll" or ud.normalize("NFD", ch)[0] not in letters or name in out:
                continue
            if name not in "abcdefghijklmnopqrstuvwxyz":
                if not font[name].components and ch not in XH_LETTERS:
                    continue  # still a capital shape
                hit = pathops.op(path_of(font, font[name]), band, pathops.PathOp.INTERSECTION)
                if list(hit.segments) and hit.bounds[0] < 64:
                    skipped.append(ch)
                    continue
            out.append(name)
        return "[" + " ".join(out) + "]", skipped

    lc_t, sk1 = fam("aoeyuws" + "cdgmnpqrvxz" + "æœøŋʒǥ")  # T before lowercase: gap 0 (a o e y u w s first, the rest 2026-12-16)
    lc_x, sk2 = fam(XH_LETTERS)
    lc_fo, _ = fam(XH_LETTERS)  # f before any x-height letter: 1 cell in (fo fa first, the rest 2026-12-16)
    lc_s, _ = fam("s")  # rs: 1 cell in (tejas, 2026-12-16)
    lc_bj, _ = fam("bdeoprsuvw")  # letters whose bottom-left leaves room for j's hook (2026-12-16)
    lc_bj = "[" + " ".join(n for n in lc_bj[1:-1].split() if "ogonek" not in n) + "]"  # an ogonek would touch the hook
    lc_bj = lc_bj[:-1] + " k_s]"  # the ks ligature ends in an s
    lc_x_p, _ = fam(XH_LETTERS.replace("y", ""))  # Py keeps the 1-cell gap (tejas, 2026-12-15)
    L = [BEGIN, "# Lowercase (2.000): see documentation/DESIGN.md", ""]
    L.append("# i and j drop their dot under a combining mark above")
    L.append("@LC_TOPMARKS = [" + " ".join(TOPMARKS) + "];")
    L.append("feature ccmp {")
    L.append(f"  sub i' @LC_TOPMARKS by {gname(0x0131)};")
    L.append(f"  sub j' @LC_TOPMARKS by {gname(0x0237)};")
    L.append("  # ... also with a mark below in between (Lithuanian į̀ į́ į̃), and on the precomposed į")
    L.append("  @LC_BELOWMARKS = [uni0326 uni0327 uni0328];")
    L.append(f"  sub i' @LC_BELOWMARKS @LC_TOPMARKS by {gname(0x0131)};")
    L.append(f"  sub j' @LC_BELOWMARKS @LC_TOPMARKS by {gname(0x0237)};")
    L.append(f"  sub iogonek' @LC_TOPMARKS by {gname(0x0131)} uni0328;")
    L.append("} ccmp;")
    L.append("")
    L.append("# marks on lowercase: a mark above keeps the gap it has on a capital")
    for m, x in TOPMARKS.items():
        L.append(f"markClass {m} <anchor {x} 0> @LC_TOP;")
    for m, x in BOTTOMMARKS.items():
        L.append(f"markClass {m} <anchor {x} 0> @LC_BOTTOM;")
    L.append("markClass uni0328 <anchor 640 0> @LC_RIGHT;")
    L.append("feature mark {")
    L.append("  lookup lc_mark_top {")
    # precomposed letters that take a second mark (Lithuanian tone marks, Elfdalian ą̊), as on the capitals;
    # a mark goes above whatever the glyph already carries
    bases += [gname(cp) for cp in (0x0105, 0x0119, 0x012F, 0x0173, 0x016B, 0x0117)]
    rows = {}
    for b in bases:
        bb = path_of(font, font[b]).bounds
        letter = font[b].components[0].baseGlyph if font[b].components else b
        lb = path_of(font, font[letter]).bounds
        rows[b] = ((lb[0] + lb[2]) / 2, bb[3] - CAP, lb[2])
        L.append(f"    pos base {b} <anchor {rows[b][0]:g} {rows[b][1]:g}> mark @LC_TOP;")
    L.append("  } lc_mark_top;")
    L.append("  lookup lc_mark_bottom {")
    for b in bases:
        L.append(f"    pos base {b} <anchor {rows[b][0]:g} 0> mark @LC_BOTTOM;")
    L.append("  } lc_mark_bottom;")
    L.append("  lookup lc_mark_right {")
    for b in bases:
        L.append(f"    pos base {b} <anchor {rows[b][2]:g} 0> mark @LC_RIGHT;")
    L.append("  } lc_mark_right;")
    L.append("} mark;")
    L.append("# a second mark stacks on a dot above, as on the capitals (GPOS runs lookups in list order, so")
    L.append("# this has to come after the lowercase mark lookups above)")
    L.append("feature mkmk {")
    L.append("  lookup lc_mkmk {")
    L.append("    pos mark uni0307 <anchor 256 256> mark @LC_TOP;")
    L.append("  } lc_mkmk;")
    L.append("} mkmk;")
    L.append("")
    L.append("# kerning, in whole cells (decided 2026-12-15). Gap 0 = the two bodies meet.")
    L.append(f"# accented letters whose mark would touch the arm keep the 1-cell gap: {''.join(sorted(set(sk1 + sk2)))}")
    L.append(f"@LC_T = {lc_t};")
    L.append(f"@LC_X = {lc_x};")
    L.append(f"@LC_FO = {lc_fo};")
    L.append(f"@LC_X_P = {lc_x_p};")
    L.append(f"@LC_BJ = {lc_bj};")
    L.append(f"@LC_S = {lc_s};")
    L.append("feature kern {")
    L.append("  lookup lc_kern {")
    L.append("    pos quoteright s -256;  # it’s: the s has nothing at its top left, so it moves in 1 cell more than the letters below; the straight quote is narrower, there it would touch (tejas, 2026-12-24)")
    L.append("    pos @K_T @LC_T -128;   # T before x-height letters and d: gap 0")
    L.append("    pos [Y Yacute Ycircumflex Ydieresis uni0232 Ygrave] @LC_X -128;   # Y before x-height letters: gap 0 (not the narrow Y (ss10): its arm reaches the x-height and would touch)")
    L.append("    pos @K_F @LC_X -128;   # F and P before x-height letters: gap 0")
    L.append("    pos @K_P @LC_X_P -128; # ... except y after P, which keeps the 1-cell gap")
    L.append("    pos [f f_f] @LC_FO -128;  # x-height letters tuck under the f's hook, 1 cell from the crossbar")
    L.append("    pos @LC_BJ j -128;     # j's hook tucks under the letter before it, 1 cell clear")
    L.append("    pos [r racute rcaron uni0157] @LC_S -128;      # rs: the s sits under the r's arm, 2 cells clear (ro ra re rd stay: closer looks cramped)")
    L.append("    pos [f f_f] [f f_f f_i f_l f_f_i f_f_l f_b f_h f_k] -128;  # ff: gap 0, also around the f ligatures")
    L.append("    pos [r racute rcaron uni0157] [period comma] -256;  # the period tucks under the r's arm; the comma meets it")
    L.append("    pos [period comma] [f f_f f_i f_l f_f_i f_f_l f_b f_h f_k] -128;  # as before 4: the mark's right edge meets the f")
    L.append("    pos [f f_f] [period comma] -256;  # the period tucks under the f's hook, like r.")
    L.append("    pos @K_J @LC_X -128;   # J before x-height letters: gap 0, like T (the top bar overhangs)")
    L.append("    pos [@K_F @K_P Y Yacute Ycircumflex Ydieresis uni0232 Ygrave] [d dcaron] -128;  # F, P and Y before d, as T")
    L.append("    pos seven @LC_X -128;  # 7am, 7pm: x-height letters sit under the 7's bar")
    L.append("    pos [dcaron lcaron tcaron] [a c e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5] -128;  # the letter tucks under the wedge of ď ľ ť")
    L.append("    pos [dcaron lcaron tcaron] [d dcaron] -256;  # ďd: the d's ascender sits 1 cell from the wedge")
    L.append("    pos [dcaron lcaron tcaron] [period comma] -256;  # as after r and f")
    L.append("    pos [a e g m n o p q z ae oe oslash eng uni01E5] [quoteright quotesingle] -128;  # don’t: the apostrophe steps up from the x-height corner; only letters whose top-right cell is empty, so nothing crowds it (tejas, 2026-12-17). Accented letters keep the gap, their marks would touch")
    L.append("    pos [quoteright quotesingle] [a c g m n o p r s ae oe oslash uni0292 uni01E5] -128;  # o’clock, we’re: the next letter moves 1 cell in, only where its top-left cell is empty (tejas, 2026-12-17)")
    L.append("    pos [l lacute uni013C lcaron L L.short Lacute uni013B Lcaron L.ss10 Lacute.ss10 uni013B.ss10] hyphen -128;  # the hyphen steps over the foot: 1 cell from the stem, like after other letters (tejas, 2026-12-18)")
    L.append("    pos @FIG_NUMR fraction.frac -256;  # the fraction bar tucks under the last numerator, as in the drawn ¼")
    L.append("    pos [@K_P @K_V @K_Y @K_T @K_J seven r racute rcaron uni0157] semicolon -128;  # ; like , : the dot and the comma's head sit 1 cell from the letter")
    L.append("    pos [@K_F f f_f dcaron lcaron tcaron] semicolon -256;  # the ; tucks under the F's middle bar, the f's hook and the ď ľ ť wedge, 1 cell clear")
    L.append("    pos [L L.short Lacute uni013B L.ss10 Lacute.ss10 uni013B.ss10] [quoteright quotesingle quotedbl quoteleft quotedblleft quotedblright] -256;  # L’Oréal: the quote moves in over the end of the foot, 2 cells from the stem (−384 read as Ľ, tejas 2026-12-18)")
    L.append("    pos [l lacute uni013C] [quoteright quotesingle quotedbl quoteleft quotedblleft quotedblright] -128;  # l’: the quote over the foot, 1 cell from the stem")
    L.append("    pos slash [a c e g o q s ae oe oslash uni0292 uni01E5] -128;  # and/or: round-shouldered x-height letters move in under the slash's upper half; letters with a left stem or top-left arm (m n p r u v w x y z) stay, closer felt tight (tejas, 2026-12-18)")
    L.append("    pos slash slash -128;  # //: 2 cells apart per row, 1 diagonally (−256 read as #, tejas 2026-12-18)")
    L.append("    pos backslash backslash -128;")
    L.append("    pos [period comma] [@K_T @K_V] -128;  # .T ,V: the mark moves 1 cell in under the top")
    L.append("    pos [period comma] @K_Y -256;  # .Y: under the arm, like Y. the other way")
    L.append("    pos [a c e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5] [T uni0162 Tcaron] -128;  # aT: x-height letters 1 cell closer under the T's bar (not Ț: its comma below meets descenders; not Y: oY felt too tight, tejas 2026-12-18)")
    L.append("    pos [a e g m n o p q z ae oe oslash eng uni01E5] @K_V -128;  # aV: only letters whose top-right cell is empty, as before the apostrophe")
    L.append("    pos [one one.pnum one.ss02 one.ss02.pnum] [@K_T @K_V @K_Y] -128;  # 1Y: the gap comes from the 1's narrow top, not its tabular width; digit pairs stay unkerned so columns line up")
    L.append("    pos [L L.short Lacute uni013B L.ss10 Lacute.ss10 uni013B.ss10] seven -128;  # L7: the 7's bar over the L's foot")
    L.append("    pos [a c e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5 b h k l] [iacute igrave] -64;  # día, país: the accented i's stem sits half a cell in under its wider mark; this brings it back to the 1-cell gap of plain i")
    L.append("    pos [a c e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5 b h k l] [icircumflex idieresis imacron] -128;")
    L.append("    pos [a c e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5 b h k l] [itilde ibreve] -192;")
    L.append("    pos [iacute igrave] [a c d e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5] -64;")
    L.append("    pos [icircumflex idieresis imacron] [a c d e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5] -128;")
    L.append("    pos [itilde ibreve] [a c d e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5] -192;")
    L.append("    pos [a c e g m n o p q r s u v w x y z ae oe oslash eng uni0292 uni01E5] @K_Y -64;  # oY: half a cell closer (−128 too tight, 0 too loose)")
    L.append("  } lc_kern;")
    L.append("} kern;")
    L.append(END)
    fea_path = UFO / "features.fea"
    fea = fea_path.read_text()
    if BEGIN in fea:
        fea = fea[:fea.index(BEGIN)] + fea[fea.index(END) + len(END) + 1:]
    # lowercase bases in GDEF
    m = re.search(r"GlyphClassDef \[([^\]]*)\]", fea)
    have = m.group(1).split()
    add = [b for b in bases if b not in have]
    fea = fea[:m.start(1)] + " ".join(have + add) + fea[m.end(1):]
    fea_path.write_text(fea.rstrip("\n") + "\n\n" + "\n".join(L) + "\n")
    print("features.fea updated")


if __name__ == "__main__":
    if "--features" not in sys.argv:
        main()
    features()

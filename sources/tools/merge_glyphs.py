"""Copy new glyphs from a fresh UFO build into the shipped fonts.

The shipped binaries in fonts/ carry kerning and features (for example ss12 and
the 1.038-1.042 kerning) that were added to the compiled fonts and are not all in
the UFO's features.fea yet, so a plain rebuild from the UFO would lose them.
This script adds only the named glyphs, with their outlines, advances and
code points, and sets the version.

    sh sources/build.sh
    python3 -I sources/tools/merge_glyphs.py 1.100 GLYPH [GLYPH ...]

Writes fonts/ttf, fonts/otf and fonts/webfonts in place.
"""
import sys
from pathlib import Path

import cffsubr
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build-out"
FONTS = ROOT / "fonts"


def set_version(font, version):
    font["head"].fontRevision = float(version)
    old = None
    for rec in font["name"].names:
        if rec.nameID == 5:
            old = rec.toUnicode().removeprefix("Version ").split(";")[0]
    for rec in font["name"].names:
        if rec.nameID in (3, 5) and old:
            rec.string = rec.toUnicode().replace(old, version)


def add_common(dst, src, names):
    order = dst.getGlyphOrder()
    new = [n for n in names if n not in order]
    dst.setGlyphOrder(order + new)
    scmap = {g: u for u, g in src.getBestCmap().items()}
    for n in names:
        dst["hmtx"].metrics[n] = src["hmtx"].metrics[n]
        for t in dst["cmap"].tables:
            if t.isUnicode():
                t.cmap[scmap[n]] = n
    if dst["post"].formatType == 2.0:
        dst["post"].extraNames = []
        dst["post"].mapping = {}
    return new


def merge_ttf(dst_path, src_path, names, version):
    dst, src = TTFont(dst_path), TTFont(src_path)
    add_common(dst, src, names)
    glyf = dst["glyf"]
    for n in names:
        glyf.glyphs[n] = src["glyf"][n]
        glyf.glyphOrder = dst.getGlyphOrder()
    dst["maxp"].numGlyphs = len(dst.getGlyphOrder())
    dst["OS/2"].recalcUnicodeRanges(dst)
    set_version(dst, version)
    dst.save(dst_path)
    return dst_path


def merge_otf(dst_path, src_path, names, version):
    dst, src = TTFont(dst_path), TTFont(src_path)
    cffsubr.desubroutinize(dst)
    cffsubr.desubroutinize(src)
    new = add_common(dst, src, names)
    dcff, scff = dst["CFF "].cff, src["CFF "].cff
    dtop, stop = dcff.topDictIndex[0], scff.topDictIndex[0]
    dcs, scs = dtop.CharStrings, stop.CharStrings
    for n in names:
        cs = scs[n]
        cs.decompile()
        cs.private = dtop.Private
        cs.globalSubrs = dcff.GlobalSubrs
        if n in dcs:
            dcs[n] = cs
        else:
            dcs.charStrings[n] = len(dcs.charStringsIndex)
            dcs.charStringsIndex.append(cs)
    dtop.charset = dst.getGlyphOrder()
    dst["maxp"].numGlyphs = len(dst.getGlyphOrder())
    dst["OS/2"].recalcUnicodeRanges(dst)
    set_version(dst, version)
    cffsubr.subroutinize(dst)
    dst.save(dst_path)
    return dst_path


def webfonts(ttf_path):
    for flavor in ("woff2", "woff"):
        f = TTFont(ttf_path)
        f.flavor = flavor
        f.save(FONTS / "webfonts" / f"RoundPegs-Regular.{flavor}")


if __name__ == "__main__":
    version, names = sys.argv[1], sys.argv[2:]
    ttf = merge_ttf(FONTS / "ttf/RoundPegs-Regular.ttf", BUILD / "RoundPegs-Regular.ttf", names, version)
    merge_otf(FONTS / "otf/RoundPegs-Regular.otf", BUILD / "RoundPegs-Regular.otf", names, version)
    webfonts(ttf)
    print(f"added {len(names)} glyphs, version {version}")

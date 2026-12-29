# Tools

`RoundPegs-Regular.ufo` in the parent folder is the editable source of truth. Build it with `sources/build.sh`.

`import_svg.py` imports newly drawn SVGs from `../svg` into the UFO (one SVG unit = 32 font units, 1-cell right sidebearing).

`add_lowercase.py` adds the lowercase from `../svg/lowercase` (2.000): a–z, ı and ȷ, the accented lowercase as letter + mark, and the lowercase `ccmp`, `mark`, `mkmk` and `kern` rules in `features.fea` (between marker comments, so a rerun replaces them). Rules in `documentation/DESIGN.md`.

`add_latin_extended.py` adds the 128 extended Latin letters, the combining dot and line below and the new ring (2.007), with their alternates, anchors and kerning. It runs once, on a 2.006 UFO. It also adds the new letters to classes and lookups inside the lowercase block, so don't rerun `add_lowercase.py` after it.

`add_cyrillic.py` adds the Russian alphabet (3.0) from `sources/svg/cyrillic/`: the drawings, Й й, the letters shared with Latin, the anchors and the kerning. It runs once, on a 2.007 UFO.

`add_african.py` adds the African Latin letters and the palochka (3.1) from `sources/svg/african/`: the drawings, the shared letters, the dotless ɨ, the anchors and the kerning. It runs once, on a 3.0 UFO.

`add_narrow.py` completes the narrow set, `ss10` (3.2), from `sources/svg/narrow/`: the letters and digits, their accented forms, alternates and abbreviation ligatures, the anchors and the substitutions. `add_narrow_kern.py` then writes the kerning, from a compiled TTF of the new source and one of the previous release. They run once, on a 3.103 UFO.

The scripts here are history, kept for transparency, not part of the normal build:

- `build.py` imports the glyph SVGs in `../svg` into a copy of the earlier game-version OTF of this typeface. That file is **not** in this repository; set `ROUND_PEGS_BASE_OTF` to a copy if you have one.
- `release.py` post-processed that output: composed accented capitals, derived glyphs, metrics, names, mark positioning.
- `export_ufo.py` produced the UFO from the finished font. `postprocess.py` adds `gasp` and a smart-dropout `prep` table to the compiled TTF.

# Round Pegs 1.112

1 new and 4 redrawn glyphs since 1.109, new drawings in colour, with the old drawing on the left:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/3sidedcoin/round-pegs-typeface/v1.112/documentation/specimens/changes-dark.png">
  <img src="https://raw.githubusercontent.com/3sidedcoin/round-pegs-typeface/v1.112/documentation/specimens/changes-light.png" width="800" alt="What changed from 1.109 to 1.112: each redrawn glyph before and after (Δ ∆; Ľ ľ; ′; ″) and the new glyphs (ˇ (alt)), drawn on a baseline with the new drawing in colour.">
</picture>

## What changed since 1.109, newest first

### 1.112
- Ľ (U+013D) now carries a small slanted wedge beside the stem instead of a caron above it, the form Slovak readers expect. The wedge is its own glyph (`caron.alt`, drawn as two diagonal cells), so it is not mistaken for an apostrophe. Ľ keeps its width and is no longer kerned against T, V and Y, where the wedge would touch
- Prime ′ (U+2032) and double prime ″ (U+2033) use the same slanted wedge, so 5′ 11″ is now told apart from the straight quotes in 5' 11"
- 417 glyphs, 507 characters
- Version bumped so installed copies are replaced

### 1.111
- Fixed kerning for the `ss06` narrow Y (and Ý Ŷ Ÿ Ỳ Ȳ) and the `ss04` P: LY now meets at gap 0 with the narrow Y too, and a period or comma after them moves in like after the default Y and P. They were missing from the kerning classes
- 416 glyphs, 507 characters
- Version bumped so installed copies are replaced

### 1.110
- Redrew Δ (U+0394, and ∆ U+2206) as one stepped shape: the walls now run straight up through each step instead of pinching in where cells stack, which made it read as a pile of rounded squares. The cells, size and spacing are unchanged; the counter's bottom corners are now square where the walls meet the base
- 416 glyphs, 507 characters
- Version bumped so installed copies are replaced

## Specimen

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/3sidedcoin/round-pegs-typeface/v1.112/documentation/specimens/header-dark.png">
  <img src="https://raw.githubusercontent.com/3sidedcoin/round-pegs-typeface/v1.112/documentation/specimens/header-light.png" width="800" alt="Round Pegs 1.112: the name set large in the font's rounded pixel capitals, then the alphabet, Latin and Gujarati digits, arrows and a line of accented letters and symbols.">
</picture>

The full specimen is attached as `specimen-sheet.png`, and every feature is shown in the [README](https://github.com/3sidedcoin/round-pegs-typeface/blob/v1.112/README.md).

Font files: `RoundPegs-Regular.otf`, `RoundPegs-Regular.ttf`, `RoundPegs-Regular.woff`, `RoundPegs-Regular.woff2`. Licensed under the SIL Open Font License 1.1.

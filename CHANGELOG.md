# Changelog

## 3.201
- **st and ct** join as discretionary ligatures (`dlig`), off by default like Th and ks. The arm of the s or c steps up into the bar of the t
- Each is as wide as the two letters side by side, so switching them on doesn't reflow text
- Existing glyphs, spacing and kerning are unchanged
- 1,023 glyphs, 770 characters

## 3.200
- **Narrow capitals and digits** (`ss10`). The narrow set now covers the whole alphabet and the figures 0–9. New: A B D G H K P Q R S V Z and all ten digits, 3 cells wide, with Q at 4 like N, O and U. M and W stay 5 wide
- **Y redrawn.** The narrow Y has shorter arms and a longer stem, which sets it apart from the new narrow V. Text already set with `ss10` will change where it has a Y
- Accented forms of all the new letters. `ss01` R, `ss03` B, `ss04` P and `ss02` 1 have narrow versions too, used when the set is on together with `ss10`. With `ss10` on, `ss06`, `ss07` and `ss09` make no difference: there is one narrow 0, 4 and K
- The narrow digits share one width, so columns line up, and `frac`, `sups`, `subs`, `sinf`, `numr` and `dnom` work from them
- The abbreviation ligatures (`dlig`) follow the narrow capitals
- Kerning for the narrow set. Two letters whose breve or tilde would meet (ẼẼ) open up by 1 cell
- The letters Russian shares with Latin (А В К Н Р, and С Е О Х as before) follow `ss10` in Russian text
- Regd. (`dlig`) takes the rounded G from 3.101
- Without `ss10`, all other glyphs, spacing and kerning are unchanged
- 1,021 glyphs, 770 characters

## 3.103
- **Ogonek and cedilla on any letter.** The combining ogonek (U+0328) and cedilla (U+0327) now carry the same tail as the drawn letters: a step out to the right of the letter's last foot, as in Ą ą į ų, and to the left of its first foot, as in Ç Ş Ņ. Before, they sat straight under or beside the letter with a small spur, most visibly on Lithuanian į̀ į́ į̃
- On letters with a descender (g j y) the tail hangs from the descender
- ǫ loses the hairline that stuck out left of its bowl
- All other glyphs, and all spacing and kerning, are unchanged
- 907 glyphs, 770 characters

## 3.102
- **Vertical line below** (U+0329), the mark some Yoruba writing uses in place of the dot below (e̩ o̩ s̩ for ẹ ọ ṣ): a 2-cell tick that hangs where the dot below sits, so it attaches to any letter, and tone marks still stack above (é̩ ò̩)
- Existing glyphs, spacing and kerning are unchanged
- 907 glyphs, 770 characters; fully supported languages go from 705 to 706

## 3.101
- **New G.** The bottom-left corner is now rounded, like C and O, which sets G further apart from 6 and C
- Ğ Ĝ Ġ Ģ Ǧ Ǵ Ḡ Ǥ follow the new G
- Spacing and kerning are unchanged
- 906 glyphs, 769 characters

## 3.100
- **African letters.** 14 more pairs, in capitals and lowercase: Ɓ Ɔ Ɗ Ǝ Ə Ɛ Ɩ Ɨ Ƙ Ɲ Ʋ Ƴ Ʉ, 25 new drawings, with ǝ sharing the shape of ə, and the saltillo Ꞌ ꞌ sharing the straight apostrophe's. They cover Hausa, Fulah, Bambara, Twi, Lingala and many other African languages, and complete Azerbaijani
- **Palochka** Ӏ ӏ, the slim I, for Chechen, Ingush, Avar, Kabardian, Adyghe and other languages of the Caucasus
- Tone marks and marks below sit on every new letter (ɛ́ ɔ̀ ə̂ ɛ̣), and ɨ drops its dot under a mark above
- Kerning follows the nearest existing letter. Small letters tuck under the hook of ɗ, as after f, and Ɲ and ɲ, whose tail hangs under the letter before, open up after a letter with a descender
- The slim I also forms between the new capitals (`calt`)
- **’s** (it’s, that’s): the s moves in 1 cell more after the curly apostrophe
- Existing glyphs and spacing are unchanged, and so is all other kerning
- 906 glyphs, 769 characters; fully supported languages go from 418 to 705

## 3.000
- **Russian.** The whole alphabet, А–Я with Ё and Й, in capitals and lowercase: 44 new drawings, Й and й built from И and и with the breve, and the letters that look the same in both scripts shared with Latin (А В Е К М Н О Р С Т Х and а е о р с у х, with Ё ё)
- The stress accent (U+0301), and any other combining mark above, sits on every Russian letter (мо́ре, язы́к)
- Kerning follows the nearest Latin letters. Small letters after Г and Т stop where the bar ends, д and л move in after У and Р, and ф after Р. A period, comma or semicolon is spaced after Г and г as after r, after т as after T, and after У as after Y
- The shared letters follow their stylistic sets in Russian text too: `ss03` for В, `ss04` for Р, `ss09` for К, and `ss10` for С Е О Х
- Existing glyphs, spacing and kerning are unchanged
- 880 glyphs, 739 characters; fully supported languages go from 411 to 418

## 2.007
- **Extended Latin:** 128 more accented letters, built from the existing letters and marks: dot above (Ḃ Ḋ Ḟ Ṁ Ṗ Ṡ Ṫ), dot below (Ạ Ḍ Ḥ Ḷ Ṃ Ṇ Ọ Ṛ Ṣ Ṭ), line below (Ḏ Ḵ Ḻ Ṉ Ṟ Ṯ), Ḫ, Ǽ, Ǣ, Ẑ, Ỹ and more, in capitals and lowercase. They complete Igbo's and Yoruba's dotted letters, traditional Irish, and the romanisation of Sanskrit and Gujarati, and take the fully supported languages from 349 to 411
- **New ring:** Å å Ů ů (and ˚ and the combining ring) now carry a small open ring, the same drawing as the degree sign, 1 cell above the letter, in place of the solid square. **Text already set with these letters changes appearance**, and Å and Ů rise 1 cell higher. ů after Y is no longer kerned, because the ring would sit on the Y's arm
- Combining dot below (U+0323) and line below (U+0331) attach to any letter, and a tone mark stacks above a letter with a dot below (Yoruba ẹ́ ọ̀)
- The new letters follow `ss01`, `ss03`, `ss04`, `ss05`, `ss09` and `ss10`, and kern like their base letters unless the mark would touch
- `usWinDescent` is now 512, so Windows doesn't clip the dot under ỵ. The line height is unchanged
- 834 glyphs, 673 characters

## 2.006
- **Stylistic sets renumbered.** The narrow Y, X, N, O and U (formerly `ss06`, `ss07`, `ss08`, `ss11`, `ss12`) now live only in the narrow-capitals set with C E F J L, and the sets close up to `ss01`–`ss10`: `ss06` slashed zero (was `ss09`), `ss07` closed four (was `ss10`), `ss08` alternate ampersand (was `ss13`), `ss09` alternate K (was `ss14`), `ss10` narrow capitals (was `ss15`). `ss01`–`ss05` are unchanged. Text set with the old numbers needs the new ones; the shapes are the same
- 674 glyphs, 543 characters

## 2.005
- **`ss15` narrow capitals:** new 3-cell C E F J L together with the narrow N O U X Y from ss06–ss12, in one set, with their accented forms (Ç É Ĵ Ĺ Ļ Ŀ and more). Ł and Ľ keep their width, which their slash and wedge need
- **Abbreviation ligatures** (`dlig`): Pvt. Ltd. Co. St. Str. Rd. Est. Estd. Std. Regd. Recd. Ld. Bd. Pd. Mr. Mrs. Dr. The capitals stay full size and the last letter is raised small over a bar or a dot that takes the place of the period. They form at the start of a word only, and with `ss15` on they use the narrow capitals
- **Small 8** (⁸ ₈, ⅛ ⅜ ⅝ ⅞) redrawn with a pinched top and the counter low, so it keeps the 8's build
- 674 glyphs, 543 characters

## 2.004
- **Figures:** superiors and inferiors (`sups`, `subs`, `sinf`), numerators and denominators (`numr`, `dnom`) and fractions (`frac`, so 3/4 becomes a stacked fraction), all from the existing small digits. New small signs ⁿ ⁺ ⁻ ⁼ ⁽ ⁾ and ₊ ₋ ₌ ₍ ₎ (Ca²⁺, x⁽ⁿ⁺¹⁾), and the fractions ⅛ ⅜ ⅝ ⅞. The small 8 (⁸ ₈) is redrawn with an open waist so it reads at its size
- **Ligatures:** ffi ffl fb fh fk tt join on by default (`liga`), and Th joins as a discretionary ligature (`dlig`)
- **Currency:** ₡ ₱ ₮. Google Fonts Latin Plus: 97 of 110 characters
- **Marks:** the cedilla and comma below hang from a corner cell with the tail to the left (ç ş ţ ŗ ņ ȩ, and Ķ from its right foot), and the ogonek hangs from the right corner with the tail to the right (ą ę į ų)
- **Spacing:** the hyphen, slash and backslash now have 1-cell sides like the other punctuation
- **Kerning:** the semicolon is kerned like the comma; L and l before quotes and the hyphen; L before 7; ŕ ř ŗ kerned like r; ď ľ ť before d; // and \\ move in, and so do round letters after /; a period or comma before T V Y; x-height letters before T and V; o, a and other round x-height letters half a cell before Y; 1 before T V Y; í ì î ï ĩ ĭ ī now space like a plain i
- 626 glyphs, 543 characters

## 2.003
- Kerning: ’ and ' move in 1 cell after an x-height letter whose top-right cell is empty (don’t, isn’t), and an x-height letter whose top-left cell is empty moves in 1 cell after them (o’clock, we’re). Letters with a filled corner there, such as u v w y, keep the gap so nothing crowds the apostrophe; accented letters keep it too, where the mark would touch
- 589 glyphs, 525 characters

## 2.002
- **Ligatures:** ff fi fl, on by default (`liga`), each one cell narrower than the plain pair; they keep the f's kerning (ff at gap 0, x-height letters and . , after an f)
- ks as a discretionary ligature (`dlig`): the s one cell closer, the k's foot running straight into the s's bottom bar
- 589 glyphs, 525 characters

## 2.001
- **Currency signs:** ₽ ₪ ₩ ₦ ₨ ₫ ₭ ₲ ₵ ₸ ₺ ₼ ₾ ₿ ฿. They sit at cap height on the baseline. Where a stroke runs through a letter it pokes 1 cell above the caps, and for ₿ ฿ ₲ ₵ ₼ ₾ also 1 cell below the baseline. ₫ has its bar at descender depth
- **Math:** ≤ ≥, with the same angle as < > and the bar at descender depth, and ∅ as a ring with a steep slash, 7 cells tall
- `ss14` alternate K (with Ķ Ǩ), taken from the core of the ₭
- Google Fonts Latin Plus: 93 of 109 characters
- 585 glyphs, 525 characters

## 2.000
- **Lowercase.** a–z now have their own shapes, drawn on a 3-cell x-height with 5-cell ascenders and 2-cell descenders. Until now lowercase letters mapped to the capitals, so text typed in lowercase changes appearance with this version; that is why it is 2.000. Use caps lock or `text-transform: uppercase` for the old look, or keep 1.111
- Added ı (U+0131) and ȷ (U+0237), and 101 accented lowercase letters (à–ỳ) built from the new letters and the existing marks. Combining marks attach to lowercase through `mark` and `mkmk`, and i and j drop their dot under a mark above (`ccmp`)
- Drawn extras: ß æ œ ø ð þ ł đ ħ ŧ ŋ ĳ ŀ ʒ ǥ ſ, plus ǯ and ǿ built from them. No lowercase letter uses a capital shape any more
- ď ľ ť take the slanted wedge beside the ascender, like Ľ (1.112), and the following x-height letter tucks under it
- Kerning for lowercase: T, Y, F and P meet the following lowercase and d at gap 0 (except Py), and so do J and 7; f moves in before x-height letters and ff meets; j's hook tucks under the letter before it; rs moves in 1 cell; a period tucks under the r's arm and a comma meets it; a period or comma before f moves in 1 cell, as before 4, and after f moves in 2 cells, as after r. Capital kerning and the `calt` rules are unchanged
- The x-height in the font's metrics is now 3 cells (384 units)
- The stylistic sets no longer change lowercase letters
- Release notes now come from GitHub's generated notes (`.github/release.yml`); the specimen script no longer writes `release-notes.md` or `specimen-sheet.png`
- 564 glyphs, 507 characters

## 1.112
- Ľ (U+013D) now carries a small slanted wedge beside the stem instead of a caron above it, the form Slovak readers expect. The wedge is its own glyph (`caron.alt`, drawn as two diagonal cells), so it is not mistaken for an apostrophe. Ľ keeps its width and is no longer kerned against T, V and Y, where the wedge would touch
- Prime ′ (U+2032) and double prime ″ (U+2033) use the same slanted wedge, so 5′ 11″ is now told apart from the straight quotes in 5' 11"
- 417 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.111
- Fixed kerning for the `ss06` narrow Y (and Ý Ŷ Ÿ Ỳ Ȳ) and the `ss04` P: LY now meets at gap 0 with the narrow Y too, and a period or comma after them moves in like after the default Y and P. They were missing from the kerning classes
- 416 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.110
- Redrew Δ (U+0394, and ∆ U+2206) as one stepped shape: the walls now run straight up through each step instead of pinching in where cells stack, which made it read as a pile of rounded squares. The cells, size and spacing are unchanged; the counter's bottom corners are now square where the walls meet the base
- 416 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.109
- Renamed the Gujarati digit glyphs from `zero-gujarati` … `nine-gujarati` to `uni0AE6` … `uni0AEF`, because hyphens are not allowed in glyph names (FontBakery `valid_glyphnames`). Shapes, code points and spacing are unchanged
- 416 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.108
- Redrew ◆ ◇ (U+25C6, U+25C7), ▲ ▴ ▼ (U+25B2, U+25B4, U+25BC), □ (U+25A1) and √ (U+221A) with rounded inner corners, so the steps curve into each other instead of meeting at a square notch, and the counter of □ is now round. Sizes and positions are unchanged
- 416 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.107
- Added `ss13` alternate ampersand: 3 cells wide and 7 tall, rising a cell above the caps and dropping a cell below the baseline like the dagger and the brackets. The default & is unchanged
- 416 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.106
- Moved the ogonek on Ǫ ǫ (U+01EA, U+01EB, and the `ss11` narrow form) to hang under the middle of the bowl, so Ǫ no longer matches Q. Ą Ę Į Ų keep their ogonek on the right
- Fixed Ŀ ŀ (U+013F, U+0140): the middle dot now sits in the crook of the L, one cell from the stem and half a cell above mid-height, and the letter takes the L's own width. It used to be a separate middle dot set three cells away
- 415 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.105
- Redrew the `ss02` alternate 1 (and its proportional form): a 3-cell 1 with a single flag cell on the second row and a full foot, so it no longer shares a top bar with the barred I
- Added matching `ss02` forms of the superscript and subscript 1 (¹ ₁), drawn with the same flag
- 415 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.104
- Redrew the 2 with a rounded top-left shoulder and a stepped diagonal, so it reads as a 2 at a glance and no longer shares the square top of the Z
- 413 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.103
- Redrew the Gujarati ૨ and ૩ (U+0AE8, U+0AE9) so the top bar turns down on a rounded shoulder like ૭, closer to the written forms. Both drop their top corners and open with the same short stroke into the shoulder, as ૨ and ૩ share their top curve in writing, and both sit further from the Latin 2 and 3
- 413 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.102
- Redrew the Gujarati ૭ (U+0AED) with a rounded top-right shoulder, closer to the written form and in step with the loops of ૧ and ૯
- 413 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.101
- Redrew the Gujarati ૩ (U+0AE9) without its bottom-left cell, so the hook joins the base on a diagonal and curls like the tail of ૨. It also sits further from the Latin 3
- 413 glyphs, 507 characters
- Version bumped so installed copies are replaced

## 1.100
- Added the Gujarati digits ૦ ૧ ૨ ૩ ૪ ૫ ૬ ૭ ૮ ૯ (U+0AE6 to U+0AEF), the first characters outside Latin. Each is drawn 4 cells wide on the 5-cell frame with the same 5-cell advance as the Latin digits, so they line up in columns. ૦ is a short 4-cell ring, so it stays distinct from the narrow O (`ss11`)
- The UFO source is in step with the fonts again: `features.fea` now has `ss12` (narrow U) and the 62 kerning pairs added in 1.038 to 1.042 (ST, the period and comma after T, J, Y, V, F, P and 7, and before 4, 7 and 9), plus the `meta` table and lowest recommended size of 8 ppem. The fonts in `fonts/` are built from it with `sources/build.sh`, which now writes the WOFF and WOFF2 files too. Shaping is identical to 1.042 for every Latin pair and feature tested
- The rebuild also fills OS/2 values that were zero (subscript, superscript and strikeout sizes) and lists every code page the font covers, not only Latin 1
- `sources/tools/import_svg.py` imports drawn SVGs into the UFO
- 413 glyphs, 507 characters
- Version moved to 1.100 to mark the first non-Latin script

## 1.042
- Kerning: SY and GT go back to the normal 1-cell gap. Tightened in 1.041, they paired up with the pairs around them and broke the rhythm of words like SYSTEM and LENGTH
- 403 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.041
- Kerning: boxes now meet in SY and GT (1 cell tighter), the period and comma before 7 and 9 move in 1 cell like the 4 (.7 ,7 .9 ,9), and T and J move in 1 cell before a period or comma (T. T, J. J,). The comma after T and J sits 1 cell past the letter's edge, because 2 cells would jam it into the stem
- 403 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.040
- Kerning: spacing of the period and comma after Y, V, F, P and 7 now follows the drawn layout, the same rule for all five letters. A period moves in 1 cell and a comma 2 cells, so the left edge of the period, or of the comma's dot, meets the right edge of the letter and the comma's tail hangs 1 cell under it. F. P. and 7. are 1 cell looser than before, and V, and Y, 1 cell tighter. The pairs before 4 are unchanged
- 403 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.039
- Kerning: a period or comma after Y and V now moves in by 1 cell instead of 2, so the gap is 2 cells for a period and 3 for a comma, the same as after F and P
- 403 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.038
- Kerning: a period or comma after F, P and 7 now tucks in by 2 cells, like Y and V, and a period or comma before 4 moves in by 1 cell (F. F, P. P, 7. 7, .4 ,4; eight new pairs, sixteen in all)
- 403 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.037
- Redrew the trademark sign (™) 3 cells tall and moved it onto the superscript line, bottom on line 4 and top on line 7, level with the degree sign
- 403 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.036
- Added `ss12` narrow U (4 cells wide, drawn by hand), with alternates for the accented forms of U (12 glyphs in all). The default U is unchanged
- 403 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.035
- Added the heart, drawn 5 cells tall on the baseline (0 to 5, 5 cells wide), mapped to both ♥ (U+2665) and ❤ (U+2764)
- 391 glyphs, 497 characters
- Version bumped so installed copies are replaced

## 1.034
- Redrew Ⓓ at 6 cells tall (−0.5 to 5.5) to match © ® ℗; it was 7 cells tall
- 390 glyphs, 495 characters
- Version bumped so installed copies are replaced

## 1.033
- Redrew © and ® as full-size 6-cell marks on the baseline (−0.5 to 5.5, same frame as the sun and moon); they were 2-cell superscripts
- Added the sound recording mark ℗ (U+2117) in the same frame
- 390 glyphs, 495 characters
- Version bumped so installed copies are replaced

## 1.032
- Redrew № with a rounder, lighter ring for the o, replacing the chunky square one
- 389 glyphs, 494 characters
- Version bumped so installed copies are replaced

## 1.031
- Added the option key ⌥ (5 cells on the baseline, from the drawn SVG)
- 389 glyphs, 494 characters
- Version bumped so installed copies are replaced

## 1.030
- Added symbols: sun ☀ and the crescent moons ☾ and ☽ (all 6 cells tall, centred on the capital height; ☽ is ☾ mirrored), the menu bars ≡ (also mapped to ☰), the vertical ellipsis ⋮ and keyboard symbols: the command key ⌘ (6 cells, centred like the sun), tab ⇥ and back-tab ⇤ (⇤ is ⇥ mirrored), and the control caret ⌃ with its opposite ⌄ (the same drawing flipped, sitting at the bottom of the capital height)
- 388 glyphs, 493 characters
- Version bumped so installed copies are replaced

## 1.029
- Kerned Y and V before a period or comma (Y. Y, V. V,) by 2 cells, so the mark tucks under the arm and ends 1 cell from the stem instead of 3 away. T. is unchanged
- Kerned ST by 1 cell: every row of the S was 2 cells from the T, and now sits 1 cell away with the T's bar overhanging the S's top-right corner
- Version bumped so installed copies are replaced

## 1.028
- Gave the short L (`L.short`, used in LL, LLL and LLY) a normal 1-cell gap; it used to run straight into the next L's stem, which looked too close. LL is now 8 cells wide instead of 7 (9 without the rule)
- Version bumped so installed copies are replaced

## 1.027
- Changed the LY kern from -2 cells to -1 cell, so the foot of the L now stops flush against the Y (gap 0, like LV and LT) instead of sliding a cell under it, which looked too close inside words
- Version bumped so installed copies are replaced

## 1.026
- Added a contextual rule for I (part of `calt`): an I with a letter on both sides takes the slim 1-cell I, so PIXEL, BIG and MILLION tighten up, while a standalone I and the first or last letter of a word (I, INK, IN, IT'S) keep their bars. Accented capital Is follow the same rule. `ss05` still forces the slim I everywhere and `calt` off returns every I to the barred form
- Version bumped so installed copies are replaced

## 1.025
- Redrew the numero sign № with a narrower N (4 cells wide instead of 5), so the glyph is 8 cells of ink instead of 9
- Version bumped so installed copies are replaced

## 1.024
- Redrew the cent sign ¢ and the dollar sign $ five cells tall (0 to 5) so they sit level with £ € ¥; both were seven cells tall. The dollar stem is now drawn as notches in the S instead of a stroke that overshoots
- Added proportional figures (`pnum`): the 1 takes a 4-cell advance (ink flush left, one cell of gap) so 11, 2019 and 1,111 close up; the `ss02` alternate 1 has its own proportional form, and `tnum` returns to the tabular 1. The default stays tabular
- 378 glyphs, 482 characters
- Version bumped so installed copies are replaced

## 1.023
- Redrew © ® ª º as small superscript forms that sit above the letters, level with ¹ ² ³ (top at 8 cells): © and ® are 2 cells wide and 3 tall (a bare c and r), ª and º are 3 wide with the underline bar kept as drawn
- Lowered § and ¶ by one cell so they run from one cell below the baseline to six above, matching $ ¢ and Q instead of sitting on the baseline
- Redrew the fractions ½ ¼ ¾ ⅓ ⅔ eight cells tall (they were ten), hanging two cells below the baseline and rising one cell above the caps, with the numerator, slash and denominator spaced so the slash stays readable at small sizes
- Redrew the ellipsis: three one-cell dots with half-cell gaps, four cells wide and on the cell grid (it was 3.5 cells)
- 376 glyphs, 482 characters
- Version bumped so installed copies are replaced

## 1.022
- Added nine more stylistic alternates, each in its own set so they can be mixed: `ss03` alternate B and `ss04` alternate P (square top-left, notched right side, matching `ss01` R), `ss05` slim I (one cell wide), `ss06` narrow Y and `ss07` narrow X (3 cells), `ss08` narrow N (4 cells), `ss09` slashed zero, `ss10` closed four, and `ss11` narrow O (4 cells). The accented forms of I, Y, N and O have alternates too (31 glyphs). Figures in `ss09` and `ss10` stay tabular. The defaults of these letters are unchanged.
- Added contextual spacing, on by default (`calt`): in LL, LLL and LLY every L except the last becomes a 3-cell short L (`L.short`) that runs straight into the next L, and every plain O in a run of two or more Os takes the narrow O (`O.ss11`), so OO is 9 cells instead of 11. Accented L and O keep their normal shapes and spacing. Turn it off with `font-feature-settings: "calt" 0`.
- LY now kerns a further cell (the L's foot slides one cell under the Y's open lower-left); LT and LV are unchanged
- Redrew the default R and B so the three letters share one corner treatment: R's top-left corner cell is now cut out (like P's) and B's top-right corner is now square. Accented R (Ŕ Ř Ŗ) rebuild from the new R. The default P is unchanged.
- Redrew the diagonal arrows ↖ ↗ ↘ ↙ (a smoother stepped diagonal)
- 376 glyphs, 482 characters
- Version bumped so installed copies are replaced

## 1.021
- Added stylistic alternates, each in its own set so they can be mixed: `ss01` alternate R (notched right side) and `ss02` alternate 1 (plain stem with a foot), both designer-drawn. The accented forms of R (Ŕ Ř Ŗ) have alternates too, and the alternate R takes combining marks. The default R and 1 are unchanged.
- Redrew ∂ (partial differential) at cap height: 4 cells wide and 5 tall, sitting on the baseline, instead of 5 wide and running from 1 cell below the baseline to 6 above, so it no longer towers over neighbouring letters
- Refined the default A: the inner curve at the foot of its left leg is now rounded, and every accented A rebuilds from it
- Figures 0–9 are now designer-drawn (sources/svg/zero.svg … nine.svg) with their corner fillets drawn in, replacing the source digits plus computed stars. Shapes are the same except small fillets added at diagonal joins on 0, 2, 4, 5, 6 and 9. Figures stay tabular (5 cells wide each).
- ℃ and ℉ now have no gap between the degree ring and the letter (the letter starts where the ring ends, with the ring sitting above the cap line as usual). Typing ° and C separately keeps the normal 1-cell gap.
- Dashes now step up in width: the en dash is 4 cells (half an em, was 3) and the em dash is 7 cells (a full em with its gap, was 5), so the em dash is clearly wider than the minus (5) and the en dash is wider than the hyphen (2). Both designer-drawn bars on the same height as before.
- Redrew ✓ at cap height: 6 cells wide and 5 tall (was 5 by 4), keeping the same 45° staircase; advance is now 7 cells
- Version bumped so installed copies are replaced

## 1.020
- Redrew S and 5 so they are no longer near-twins: S now has a short, rounded top bar and 5 a flat, full-width top. They differ in three cells instead of two, and the difference sits in the top bar where the eye looks. The accented S letters rebuild from the new S; the superscript and subscript 5 are unchanged.
- The 5 is now a drawn glyph (sources/svg/five.svg) instead of the source digit plus corner stars
- Version bumped so installed copies are replaced

## 1.019
- Added ∆ (U+2206 increment, shared with the Greek capital delta U+0394), ▪ (U+25AA) and Ⓓ (U+24B9), all designer-drawn. ∆ is a 5-cell hollow triangle with the star fillets at its diagonal joins; ▪ is 2×2 cells, centred on the middle of the cap height (half-cell vertical offset); Ⓓ is a 6×7 ring from 1 cell below the baseline to 6 above, with a solid d-shaped letter inside.
- Version bumped so installed copies are replaced

## 1.018
- Added Ω (U+2126 ohm sign and U+03A9 Greek capital omega share one glyph), √ (U+221A), ℮ (U+212E) and ℓ (U+2113), all designer-drawn. Ω, √ and ℮ are 5 cells wide at cap height; ℓ is 4 wide and runs from 1 cell below the baseline to 6 above.
- Version bumped so installed copies are replaced

## 1.017
- Added ∂ ∏ ∑ (U+2202, U+220F, U+2211) and π (U+03C0), designer-drawn; ∂ ∏ ∑ run from 1 cell below the baseline to 6 above and are 5 cells wide, π is cap height
- Added ✓ check mark (U+2713), designer-drawn, 5 cells wide and 4 tall
- The cedilla now hangs from the letter: the mark moved up 1 cell so it joins the base instead of floating 1 cell below it. Applies to Ç Ş Ģ Ķ Ļ Ņ Ŗ Ţ and the spacing and combining cedilla (the comma-below on Ș Ț is unchanged). Ç and the rest descend 1 cell instead of 2.
- Version bumped so installed copies are replaced

## 1.015
- Redrew the degree sign ° as a simplified round ring (4 cells around a hole, the same construction as º); ℃ and ℉ pick it up
- Added ℃ (U+2103) and ℉ (U+2109), composed from the degree sign and C / F with the same spacing as typing them, so pasted text with the combined characters stays in the font. Version bumped so installed copies are replaced.

## 1.014
- Version bumped so installing the new files replaces 1.013 in font managers and design tools
- Simplified the en dash and em dash to plain bars (no decorative pinch); en dash is 3 cells wide, em dash 5
- Added ≠ ≈ ∫ ∞ ⟨ ⟩ and the geometric shapes ■ □ ▲ ▴ ▶ ▸ ▼ ▾ ◀ ◂ ◆ ◇ ◊ (19 glyphs). ≠ and ≈ were re-fitted to the cell grid; ▶ ▸ ▾ ◀ ◂ are rotations and flips of the drawn triangles. Hollow triangles are intentionally not included.
- Added ′ ″ prime and double prime (U+2032-2033), as separate glyphs sharing the straight-quote outlines; they can be redrawn slanted later without other changes
- Added ↔ ↕ (U+2194-2195), ⅓ ⅔ (U+2153-2154), ⁄ fraction slash (U+2044), ‖ double vertical line (U+2016) and № (U+2116), all designer-drawn; ↕ and ⁄ ‖ run from 1 cell below the baseline to 6 above
- Added ↖ ↗ ↘ ↙ (U+2196-2199), designer-drawn diagonal arrows, 4 cells wide and 5 tall

## 1.013
- Added µ ¬ † ‡ ƒ ‰ (U+00B5, U+00AC, U+2020, U+2021, U+0192, U+2030), designer-drawn: Windows-1252 is now complete
- Added ⁰ ⁴ ⁵ ⁶ ⁷ ⁸ ⁹ (U+2070, U+2074-2079) and ₀-₉ (U+2080-2089), designer-drawn; superscripts are 3 cells wide and 4 tall, subscripts reuse the same outlines, 2 cells below the baseline to 2 above
- Added ¦ broken bar (U+00A6) and ¤ currency sign (U+00A4); redrew %
- Fractions use the new ¹ numerator with a full-width foot; ¹ redrawn to match
- Added ¼ ½ ¾ (U+00BC-00BE), designer-drawn; they run from 2 cells below the baseline to 1 em
- Redrew ± to fit cap height (5 cells), plus above minus
- Added superscripts ¹ ² ³ (U+00B9, U+00B2, U+00B3), raised 3 cells above the baseline and reaching 1 em, 4 cells tall and 3 wide
- Added ± (designer-drawn)
- Kerning for three pairs only: LV, LY and LT move in by 1 cell so they sit flush (all other pairs keep the default 1-cell gap)
- Word space reduced from 4 to 3 cells
- Design rules for widths and spacing documented in `documentation/DESIGN.md`

## 1.012
- Lithuanian and dictionary tone marks: acute, grave and tilde now attach to Ą Ę Į Ų Ė İ Ū; over Ė, İ and Ū (and i + dot above) the second mark stacks two cells higher via GPOS mark and mkmk. No new drawings. Stacked marks reach 1.25 em above the baseline (above the 1.0 em ascender); vertical metrics are unchanged, usWinAscent raised to cover them.

## 1.011
- Added Ŋ ŋ Ŧ ŧ Ǥ ǥ Ʒ ʒ Ǯ ǯ (designer-drawn Ŋ, Ŧ, Ǥ, Ʒ; Ǯ composed) for Sami, Finnish and Norwegian coverage

## 1.010
- Name table: added description (nameID 10) noting origin in the game Shade, Shade, Hide!!!; designer and vendor URL https://3sided.co.in
- README, description and article now state the origin

## 1.009
- Renamed the family from Edge Case to Round Pegs

## 1.009 (source)
- Added UFO source (sources/RoundPegs-Regular.ufo), fontmake build, config.yaml

## 1.009
- Added Ǿ ǿ Ẽ ẽ ſ ʻ ʼ Ĳ ĳ Ŀ ŀ for language coverage (FontBakery: 0 FAIL, 0 ERROR)

## 1.007
- Copyright record points to the real repo; added Google Fonts packaging drafts

## 1.006
- Redrawn ª

## 1.005
- Added © ® ª º; all Google Fonts required codepoints now covered

## 1.004
- New ¶ with a visible bowl

## 1.003
- Added § ¶ « » ‹ › °

## 1.002
- New ẞ: open middle

## 1.001
- Renamed to Round Pegs; added accented Latin, extra letters, marks

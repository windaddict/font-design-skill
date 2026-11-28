# Spacing comparison, 0.14.0

WHAT IT'S FOR: the record of the before and after the operator rules on (`spacing-acceptance` and `tiki-hand-pairs-ruling`) for the change that makes the spacing profile read every edge of the polygons it measures (issue #33, `docs/plan-square-end-spacing.md`). It says what was compared, where the pictures are on the machine that built them, and the figures of the plan measured again on the finished tree. Nothing it draws is committed: `out/` is ignored.

## What is compared

- Generators: after, `scripts/gen.js`, sha256 `d857dea6892a5d46bfd920cc75d9e6352522794da8766eabb8f33baff9295ead`; before, `scripts/gen.js` at commit `0b50003` (0.13.0), sha256 `af0ecc2b027cb06f7c8afb04d178b9b2f8c8b6a7061408948a5d74b213f103e4`.
- Examples: neutral (roman, italic), bract (roman), driftwood (roman, italic) and tiki-terminal (roman). "Before" is `git archive 0b50003` unpacked to `out/square-end-spacing/before/` and built there with that tree's own `scripts/build.py` and this repository's `.venv` (Bract with `--no-requirements`). "After" is the same four examples built from the finished tree (`examples/*/out`). Both sides use the finished tree's `font.json` for the diff, so Tiki Terminal's before build has the 0.13.0 zero list and the after build the regenerated one.
- Titles: `scripts/diff.py out/square-end-spacing/diff-<example> --font examples/<example>/font.json --before out/square-end-spacing/before/examples/<example>/out --sizes 40 80`, one run per example: every title at every named instance, before, after and difference, with the by-value list. Renders changed: neutral 96 of 96, bract 50 of 50, driftwood 30 of 30, tiki-terminal 56 of 56.
- Pair sheet (Tiki Terminal): a copy of the face folder without `out/` at `out/square-end-spacing/pairs/face/` whose `titles` are `7T TY Zz ES L7 rt`, `ET FT LT EZ zz 27`, `RECORDS $12.00` and `Tonight's :4 ;4 Tw` (the whole folder was copied because `font.json` names its concepts and skeletons beside it), run through `diff.py` at 80 px with `--before` and `--after` naming the two `out` folders: 16 of 16 renders changed.

## Where the pictures are

On the machine that built them, under `out/square-end-spacing/`: `diff-neutral/`, `diff-bract/`, `diff-driftwood/`, `diff-tiki-terminal/` and `diff-pairs/`, each with a `diff.md` that lists the renders by share changed and one PNG per changed render (before, after and difference stacked). The closing session published the comparison as a private page on 2026-11-28: https://claude.ai/artifact/LU7LosakaP8Fw1gJtcKhTX. It sets the same text live in the 0.13.0 and 0.14.0 fonts with an overlay: Tiki Terminal in four builds (with and without its zero list), and the neutral, Bract and Driftwood examples, roman and italic. It does not show the PNGs above.

## The clearance, before and after (0.1)

Counted with `tests/test_square_end_spacing.py` run against the 0.13.0 `scripts/` (named by `FONT_DESIGN_SQUARE_SCRIPTS`) and against the finished tree. Pairs are ordered pairs of glyphs outside the `prof` set (plan 0.3), kerned outlines whose smallest horizontal gap over the bins both have ink in is under `14 + 0.05 W`, with the kern not at its cap.

| Master | Pairs under the clearance, 0.13.0 | Smallest gap, 0.13.0 | Finished tree |
|---|---|---|---|
| neutral roman TextRegular, TextBold, DisplayRegular, DisplayBold | 1,556, 2,178, 1,668, 2,614 | -3.4, -43.9, 5.8, -22.5 | 0 |
| neutral italic Regular, Bold | 889, 1,645 | -19.5, -24.1 | 0 |
| bract roman, four masters | 1,478, 2,379, 1,179, 1,938 | 2.8, -5.1, -23.2, -0.4 | 0 |
| driftwood roman Regular, Bold; italic Regular, Medium | 1,507, 2,596; 1,026, 1,376 | -28.6, -43.9; -31.8, -35.8 | 0 |
| tiki-terminal Reg, Bold, RegLean, BoldLean | 1,948, 3,568, 1,984, 3,604 | -120.9, -129.1, -120.9, -129.1 | 0 |

Profile bins that differ from the outline's edges, glyphs outside the `prof` set only (`test_the_profile_is_the_outline_read_edge_by_edge` against 0.13.0): Tiki Terminal 8,259, 8,689, 8,257 and 8,682 bins on 121 glyphs per master (the plan's 9,073 to 9,525 counted all 133 glyphs); the other examples 7,054 to 7,413 per master on 112 to 118 glyphs; the finished tree 0. Tiki Terminal's contour scan (`tests/pair_gap.py --under 12` on the committed face, five locations): 0 pairs under 12, 19,038 measured at each location.

## Advances and kerns moved (0.2)

Unrounded, new generator against 0.13.0, every key of `G`, every master (`tests/joint_spacing_probe.js` with the two generators, each example's `font.json`). Every advance move is positive; the smallest is 0.003 units and the largest 76.7 (italic `z`, neutral Bold).

| Example and master | Glyphs whose rounded advance changes | Largest advance moves, in units | Ordered pairs whose rounded automatic kern changes | Largest kern move |
|---|---|---|---|---|
| neutral roman TextRegular | 73 | Z +10.3, z +9.5, # +8.7, E +8.3 | 6890 of 17161 | 24.6 (7 before V, -28.9 to -4.3) |
| neutral roman TextBold | 81 | E +21.0, É +21.0, È +21.0, Ê +21.0 | 6986 of 17161 | 152.5 (& before 2, -147.2 to 5.4) |
| neutral roman DisplayRegular | 65 | E +9.0, É +9.0, È +9.0, Ê +9.0 | 6082 of 17161 | 23.0 (7 before V, -21.7 to 1.3) |
| neutral roman DisplayBold | 60 | E +7.2, É +7.2, È +7.2, Ê +7.2 | 6727 of 17161 | 52.9 (z before z, -111.1 to -58.3) |
| neutral italic Regular | 68 | z +33.4, Z +25.1, 7 +16.8, 1 +9.2 | 7202 of 17161 | 52.3 (+ before 4, -83.3 to -31.1) |
| neutral italic Bold | 67 | z +76.7, Z +69.7, 2 +36.0, 7 +22.8 | 10172 of 17161 | 80.9 (& before 2, -75.5 to 5.4) |
| bract roman TextRegular | 50 | # +8.9, + +8.0, z +6.4, Z +5.6 | 5847 of 17161 | 15.8 (e before #, -22.8 to -7.0) |
| bract roman TextBold | 68 | E +12.7, É +12.7, È +12.7, Ê +12.7 | 6379 of 17161 | 130.1 (K before 2, -124.9 to 5.2) |
| bract roman DisplayRegular | 62 | z +5.9, E +5.8, É +5.8, È +5.8 | 4232 of 17161 | 56.4 (& before Z, -53.2 to 3.2) |
| bract roman DisplayBold | 38 | # +7.1, 2 +2.8, 5 +2.0, c +0.9 | 4159 of 17161 | 26.3 (E before +, -96.3 to -70.0) |
| driftwood roman Regular | 62 | # +9.1, z +8.9, + +8.0, Z +7.0 | 6340 of 17161 | 73.5 (& before 2, -84.2 to -10.7) |
| driftwood roman Bold | 50 | # +14.3, E +11.5, É +11.5, È +11.5 | 6784 of 17161 | 76.9 (Z before A, -146.3 to -69.4) |
| driftwood italic Regular | 41 | z +42.4, Z +39.7, 2 +21.2, 7 +13.8 | 6220 of 17161 | 54.6 (& before 2, -52.9 to 1.7) |
| driftwood italic Medium | 58 | z +58.9, Z +54.3, 2 +28.3, 7 +18.6 | 9405 of 17161 | 69.2 (x before Z, -129.6 to -60.5) |
| tiki-terminal roman Reg | 98 | È +24.1, É +24.1, E +23.9, Ê +23.9 | 12901 of 17689 | 132.5 (& before J, -155.5 to -23.0) |
| tiki-terminal roman Bold | 110 | Ë +33.3, E +33.2, É +33.2, Ê +33.2 | 13398 of 17689 | 176.5 (Z before ), -170.0 to 6.5) |
| tiki-terminal roman RegLean | 97 | È +24.1, É +24.1, Ê +23.9, Ë +23.7 | 13148 of 17689 | 132.5 (& before J, -155.5 to -23.0) |
| tiki-terminal roman BoldLean | 109 | Ë +33.3, É +33.2, Ê +33.2, È +33.2 | 13688 of 17689 | 176.5 (Z before ), -170.0 to 6.5) |

Kern pairs written and woff2 bytes, each example built before and after (`out/manifest.json` of each build):

| Example group | Kern pairs, before to after | woff2 bytes, before to after |
|---|---|---|
| neutral roman | 4,368 to 4,243 | 91,540 to 90,008 |
| neutral italic | 4,719 to 4,731 | 48,216 to 47,864 |
| bract roman | 4,100 to 4,029 | 86,228 to 85,800 |
| driftwood roman | 4,363 to 4,237 | 44,708 to 44,316 |
| driftwood italic | 4,805 to 4,794 | 43,348 to 43,112 |
| tiki-terminal roman (with its regenerated zero list) | 2,822 to 3,386 | 71,060 to 72,700 |

Tiki Terminal reads 3,386 pairs and 72,700 bytes on the finished tree, against the plan's prototype 3,378 and 72,532. Every other figure above equals the prototype's.

## The 18 hand pairs (0.5)

The automatic kern each hand pair replaces, per master (Reg, Bold, RegLean, BoldLean), 0.13.0 then the finished generator, rounded. The hand values are unchanged.

| Pair | Hand value | Automatic, 0.13.0 | Automatic, 0.14.0 |
|---|---|---|---|
| r r | -80 | -133, -159, -110, -133 | -113, -133, -91, -103 |
| E O | -60 | -128, -78, -158, -105 | -111, -78, -139, -102 |
| c l | -30 | -99, -77, -99, -77 | -102, -78, -102, -78 |
| c b | -30 | -98, -75, -98, -75 | -102, -76, -102, -76 |
| c h | -30 | -99, -75, -99, -75 | -102, -76, -102, -76 |
| c k | -30 | -98, -75, -122, -97 | -102, -76, -125, -98 |
| c i | -30 | -104, -77, -121, -92 | -103, -81, -123, -94 |
| C : | -15 | -61, -28, -61, -28 | -65, -37, -65, -37 |
| $ 1 | -15 | -56, -29, -56, -29 | -55, -32, -55, -32 |
| v 1 | -30 | -74, -86, -74, -86 | -78, -79, -78, -79 |
| 1 2 | +20 | -107, -137, -107, -137 | -90, -79, -90, -79 |
| s t | -25 | -57, -65, -57, -65 | -48, -26, -48, -26 |
| r ) | -60 | -143, -105, -141, -96 | -146, -104, -142, -97 |
| t ' | -15 | -50, -50, -50, -50 | 0, -37, 0, -37 |
| 2 . | 0 | -50 each | 0, -11, 0, -11 |
| 2 , | 0 | -50 each | 0, -11, 0, -11 |
| D S | 0 | -89, -100, -89, -100 | -89, -81, -89, -81 |
| R D | 0 | -20, -17, -20, -17 | -20, -18, -20, -18 |

## Raster budgets

`raster.budget.decimation` is raised on three faces to the reading plus 3, because the reading moved with the sidebearing while no outline changed shape (plan 0.6).

| Face | Reading on the finished tree | Budget |
|---|---|---|
| Driftwood example, italic `Regular@80px`, `V` | 51 (roman `Bold@80px` `exclam` reads 48) | 54 |
| Tiki Terminal, `Bold@80px` and `BoldLean@80px`, `quotedblright` | 55 | 58 |
| the swelled test face of `tests/test_cut_step.py`, `DisplayBold@80px`, `z` | 50 (plan prototype; this record did not build it) | 53 |

The neutral and Bract examples keep the budget of 48 and read 44 (neutral roman `TextRegular@80`, `DisplayRegular@80`, `copyright`, `quotedblright`) and 41 (Bract `TextRegular@80`, `f_f`).

## Implementer's reading

Measured: the tables above, by the commands named in each section. The finished tree's figures equal the plan's prototype figures except the Tiki Terminal kern count and bytes (3,386 and 72,700 against 3,378 and 72,532) and the profile-bin counts, which here exclude the `prof` glyphs. Tests 1 to 4 of `tests/test_square_end_spacing.py` and `tests/test_square_end_scope.py` pass on the finished tree (5 passed), and the clearance and profile tests fail on 0.13.0's `scripts/` with the counts given.

Looked at: one picture, `diff-pairs/roman-bold-80px-7t-ty-zz-es-l7-rt.png`. In it the `E` and the `L` stand further from the letter before them, the `ES` and `L7` pairs keep a visible gap and no two letters of the sheet touch. I did not look at the other 15 pair-sheet pictures, the title pictures of the four examples or the italic `z`, `Z`, `2`, `7`; they are for the operator.

Not shown by this record: containment, a location between the five scanned, a pair that involves a glyph reading a `prof` body outside Tiki Terminal (plan 0.3), and how the new advances read in running text.

## Operator ruling

- `spacing-acceptance`, 2026-11-28: accepted. The operator accepted the respaced advances and kerns of the four examples as built, not the kern-only alternative, and the raised raster budgets (Driftwood example 54, reading 51; Tiki Terminal 58, reading 55). The ruling was given in the session after the comparison page above and the Impasse build review; the capped italic `f` pairs (`CHANGELOG.md`, 0.14.0, Fixed) were reported before it.
- `tiki-hand-pairs-ruling`, 2026-11-28: keep as they are. The 14 non-zero hand values and the 4 review zeros stay unchanged on the new sidebearings, and the zero list stays at 2,225 pairs under the 30-unit rule.

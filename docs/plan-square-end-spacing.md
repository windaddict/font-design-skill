# Plan: the spacing profile reads every edge (issue #33, version 0.14.0), as built

WHAT IT'S FOR: the build plan for the fix of issue #33, "automatic kerns pull square stroke ends together until
the outlines touch". It says what changes in `scripts/gen.js`, what that change does to every face this repository
builds, which tests prove it, and which decisions stay with the operator. A reviewer reads this file, not the
planner's reply, so every declaration a reviewer may challenge is written here.

Slug `square-end-spacing`. Base commit `0b50003` (`main`, version 0.13.0). Written 2026-11-27.

**How to read the figures.** Every figure marked **(prototype)** was measured by the planner on 2026-11-27 on this
machine (darwin, node 26.13.1) with the reference implementation of section 1 applied to scratch copies of
`scripts/`. No file of the repository was changed. The implementer measures each figure again on the finished
tree before writing it into a document, and says so where a figure differs. **(inferred)** marks a statement the
planner did not verify.

**Three results the request did not expect**, each measured below and each left to an operator item:

1. The fix moves advances as well as kerns, on every face (0.2). On the two examples that copy shipped faces, the
   italic `z`, `Z`, `2` and `7` widen by 14 to 59 units and `E` by 3.5 to 12.7.
2. Tiki Terminal's zero list shrinks from 2,711 pairs to about 2,233 and cannot be dropped (0.4).
3. Three builds are refused by the raster self-check at the old budget, although no outline changed shape (0.6).

## As built

Written 2026-11-27 by the batch that landed the baseline, the genre record, the comparison and the documents. The departures of the earlier items are in the diff and the CHANGELOG; this section lists what the finished tree gave that the plan's prototype did not, and what this batch could not do.

- **Tiki Terminal on the finished tree** reads 3,386 kern pairs and 72,700 woff2 bytes (prototype 3,378 and 72,532), with 2,225 zero hand pairs, 519 of the 0.13.0 list dropped and 33 added (prototype 2,233, 514 and 36). The 14 non-zero values and the 4 review zeros are unchanged. `tests/test_tiki_terminal.py` passes 8 of 8, `build.py --check` reports "font identical, manifest identical" and the FontBakery gate "0 unaccepted, 2 accepted".
- **The profile-bin counts of 0.1** (9,073 to 9,525 in Tiki Terminal) counted all 133 glyphs. `test_the_profile_is_the_outline_read_edge_by_edge` leaves the `prof` glyphs out, and on 0.13.0 it reads 8,259 to 8,689 bins on 121 glyphs per Tiki Terminal master, 7,054 to 7,413 on 112 to 118 glyphs in the other examples. The pair counts of 0.1 are not the prototype's: the same test of 0.13.0 gives 889 to 3,604 ordered pairs per master (`docs/reviews/comparison-0.14.0.md`).
- **Every advance and kern figure of 0.2 and every row of 0.5 equals the prototype's** when measured again on the finished tree (`docs/reviews/comparison-0.14.0.md`).
- **The raster readings**: Driftwood italic `Regular@80px` `V` reads 51 (budget 54), Tiki Terminal `Bold@80px` and `BoldLean@80px` `quotedblright` 55 (budget 58). The neutral and Bract examples keep 48 and read 44 and 41. The swelled test face's reading of 50 is the prototype's; this batch did not build it.
- **The Tiki Terminal font suite** (README command, six tests deselected) reads 66 passed, 5 skipped, 6 deselected; section 14 of `references/testing.md` had recorded 64.
- **The baseline** holds the `darwin/26` entry only, with `baseline_rev` `COMMIT_A`. The two tests the plan names are red on the placeholder shape check and no other test of `tests/test_backward_compat.py` or `tests/test_ci_workflow.py` is.
- **The genre record** is `docs/reviews/genres-0.14.0.md`, read by the implementer at Regular only, on all ten recipes, with `EFLTZ zz 2457 TY ES L7 rt HEFT` in the specimen line. Medium and Bold were not rendered. It holds node 26 digests only; node 20 and 22 come from CI (`genre-review-acceptance`). All ten verdict words stand and all ten dates are 2026-11-27.
- **The comparison record** is `docs/reviews/comparison-0.14.0.md`. No page was published by the build; the closing session published one on 2026-11-28 and wrote its link into the record. The implementer looked at one pair-sheet picture of sixteen.
- **`references/traps.md`**: the title said "thirty-one things" while the table had 46 rows; it now says forty-seven, and the contents line gains item 47.
- **`references/testing.md`** section 16 records the watches this batch ran: (a) and (b) of `tests-square-end-red`, the mutation of the scope test, `mutate.py --only profile-points --only headsink --only xh-` (21 RED), Q3 of the quote test, and the five Tiki Terminal zero-list watches. It does not record the watches of the six since-revision files or of the four measured-literal files, which this batch did not repeat, and it does not record a watch of `TIKI-SQUARE-ENDS:`.
- **`CLAUDE.md`**: the layer 2 count is 844 tests, and the smoke figure is the one the run at the end of this batch gave (see that file).

## 0. Findings

### 0.1 The defect, measured

`glyph()` builds the spacing profile from polygon points (`profs.forEach`, `scripts/gen.js` line 1387): for each
of 54 bins of 20 units from y = -260, the leftmost and rightmost point. The two long edges of a stroke body are
sampled every few units, so they have a point in every bin. The cap that closes a stroke end is one segment with
two points, and so are the long edges of a beak, a taper and a serif. A bin that such a segment crosses without a
point in it reads whatever lies behind the segment.

The profile sets two things, and both are wrong where a bin misses an edge:

- **the sidebearings**, from the mean depth of the profile over the band between the baseline and the x-height or
  cap height (`mL`, `mR`);
- **the automatic kern**, from the mean gap of two profiles, and the kern's clearance clamp
  (`k >= 14 + 0.05 W - minRaw`), which reads the same two profiles.

Measured on `main` with two independent restatements (a profile clipped from the output polygons, section 4):

| What | Before the fix | With the fix (prototype) |
|---|---|---|
| Tiki Terminal, per master: profile bins that differ from the outline's edges (of 14,364) | 9,073 to 9,525, on all 133 glyphs | 20 to 28, all on the glyphs that read a `prof` body (0.3) |
| Tiki Terminal, per master: ordered pairs whose kerned outlines come under the clearance in some bin (of 11,664 without the `prof` glyphs) | 1,948 to 3,604; the worst overlap is 129 units (`r` before `T`, Bold) | 0 |
| The same count on the neutral, Bract and Driftwood examples (14 masters) | not counted | 0 |
| Tiki Terminal built with only its 14 non-zero hand pairs, `tests/pair_gap.py` at five locations: kern-set pairs that touch or cross / under 12 / under 16 / under 30 units | 424 / 606 / 724 / 2,707 | 2 / 38 / 77 / 2,229 |

The request gives 607 pairs under 12; the planner counted 606 with `gap < 12` on values rounded to 0.1.

### 0.2 The fix moves advances as well as kerns, on every face

The request expects the three serif examples to change "wherever they have square-ended level strokes". They
change more widely than that, because one profile sets both the sidebearing and the kern, and a beak, a taper
and a serif have long edges too. The moves below are before rounding, new generator against `main`, every key of
`G`, every master (prototype, `tests/joint_spacing_probe.js` with the two generators):

| Example and master | Glyphs whose rounded advance changes | Largest advance moves, in units | Ordered pairs whose rounded automatic kern changes | Largest kern move |
|---|---|---|---|---|
| neutral roman TextRegular | 73 | Z +10.3, z +9.5, # +8.7, E +8.3 | 6,890 of 17,161 | 24.6 |
| neutral roman TextBold | 81 | E +21.0 | 6,986 of 17,161 | 152.5 (`&` before `2`, -147.2 to 5.4) |
| neutral roman DisplayRegular | 65 | E +9.0 | 6,082 of 17,161 | 23.0 |
| neutral roman DisplayBold | 60 | E +7.2 | 6,727 of 17,161 | 52.9 |
| neutral italic Regular | 68 | z +33.4, Z +25.1, 7 +16.8 | 7,202 of 17,161 | 52.3 |
| neutral italic Bold | 67 | z +76.7, Z +69.7, 2 +36.0, 7 +22.8 | 10,172 of 17,161 | 80.9 |
| bract roman TextRegular | 50 | # +8.9, + +8.0, z +6.4, Z +5.6, E +3.5 | 5,847 of 17,161 | 15.8 |
| bract roman TextBold | 68 | E +12.7 | 6,379 of 17,161 | 130.1 (`K` before `2`) |
| bract roman DisplayRegular | 62 | z +5.9, E +5.8 | 4,232 of 17,161 | 56.4 |
| bract roman DisplayBold | 38 | # +7.1, 2 +2.8 | 4,159 of 17,161 | 26.3 |
| driftwood roman Regular | 62 | # +9.1, z +8.9, + +8.0, Z +7.0, E +6.2 | 6,340 of 17,161 | 73.5 |
| driftwood roman Bold | 50 | # +14.3, E +11.5 | 6,784 of 17,161 | 76.9 |
| driftwood italic Regular | 41 | z +42.4, Z +39.7, 2 +21.2, 7 +13.8 | 6,220 of 17,161 | 54.6 |
| driftwood italic Medium | 58 | z +58.9, Z +54.3, 2 +28.3, 7 +18.6 | 9,405 of 17,161 | 69.2 |
| tiki-terminal Reg | 98 | E +23.9 to +24.1 with its accents | 12,901 of 17,689 | 132.5 |
| tiki-terminal Bold | 110 | E +33.2, + +27.2, # +24.8 | 13,398 of 17,689 | 176.5 |

Every advance move is positive: a bin that now sees an edge is shallower, so the sidebearing grows. The italic
`z`, `Z`, `2` and `7` move most because an italic group measures its sidebearings on the band only, and the end
of a sheared bar has its outer corner outside the band, so the band never saw the bar's end.

Kern pairs written and woff2 bytes, each example built before and after (prototype, `out/manifest.json`):

| Example group | Kern pairs, before to after | woff2 bytes, before to after |
|---|---|---|
| neutral roman | 4,368 to 4,243 | 91,540 to 90,008 |
| neutral italic | 4,719 to 4,731 | 48,216 to 47,864 |
| bract roman | 4,100 to 4,029 | 86,228 to 85,800 |
| driftwood roman | 4,363 to 4,237 | 44,708 to 44,316 |
| driftwood italic | 4,805 to 4,794 | 43,348 to 43,112 |
| tiki-terminal roman (with its new zero list, 0.5) | 2,822 to 3,378 | 71,060 to 72,532 |

What does not change: every outline is the 0.13.0 outline moved along x by one amount per glyph. Measured on all
four examples, 2,366 glyph draws: 0 differ in polygon count, point count, edge runs, branch record or minimum
stroke; 1,937 moved; the largest departure from a pure x shift is 2.3e-13 units (prototype).

### 0.3 `prof` stays

**The scope of the fix, stated once and repeated in every document that claims it (finding F001).** The fix
guarantees the clearance for the polygons the profile measures. For a glyph that reads a `prof` body, the profile is
the substitute body's, not the drawn outline's, so a pair that involves such a glyph may still come closer than
`14 + 0.05 W` in the drawn outlines. Nothing in this plan measures that for the neutral, Bract and Driftwood
examples: the counts of 0.1 leave the `prof` glyphs out, tests 2 and 3 leave them out, and test 4 and the contour
scan cover Tiki Terminal only (and in Tiki Terminal test 4 does see them, at five locations). The plan therefore
makes no claim about outline collisions for `prof` pairs outside Tiki Terminal. The CHANGELOG "Fixed" entry, trap
47, `references/generator.md` section 8 and the header of `tests/test_square_end_spacing.py` each carry this limit
(items `version-bump`, `docs-generator-traps-testing`, `tests-square-end-red`). Measuring it, at the masters and at
an intermediate location, is offered under "Looked at and not chosen" as a follow-up issue.

Since 0.9.0 and 0.10.0 some polygons carry a `prof`, a substitute body the profile reads in place of the drawn one
(the body before a head sink, a corner or leaning serif end as 0.9.0 cut it). This plan keeps `prof` and reads its
edges. Measured with the fix on both sides, 0.9.0's promise still holds exactly: against the 0.9.0 generator given
the same edge reader, no advance or profile moves outside `G` and the italic `r`, no kern moves outside the three
rules of `tests/joint_changes.py`, and the bounded moves are 0.0164, 0.0167 and 0.0372 units at most on the
neutral, Bract and Driftwood examples, under the bound of 0.05 (prototype).

The glyphs that read a `prof` are the only ones whose profile is not the drawn outline's: `2 4 5 7 Z z e` and the
accented `e` in every roman master, `M` in the serif romans, `E` in Tiki Terminal's lean masters, and
`2 4 5 7 E F G L W Z [ ] fl z` with the accented `E` in the italics (`w` too in Driftwood's). Reading the drawn
polygon there is a separate change: see "Looked at and not chosen".

### 0.4 The zero list shrinks and does not go away

`examples/tiki-terminal/README.md` says the zero list "exists because of the generator limit" and "when the
generator reads stroke edges instead of polygon points, drop it". The measurement does not support dropping it.
With the fix, built with only the 14 non-zero hand pairs, 2,229 kern-set pairs are still under 30 units
(prototype). By 5-unit band: 4 under 5, 19 from 5 to 10, 38 from 10 to 15, 315 from 15 to 20, 1,243 from 20 to
25, 610 from 25 to 30. Three causes remain, none of them the point profile:

1. **The operator's 30-unit rule is stricter than the kern's clearance.** The clamp holds a pair at
   `14 + 0.05 W`: 19.7 units at Regular (W 114) and 22.55 at Bold (W 171). 2,168 of the 2,229 pairs sit between
   15 and 30 units, where the clamp puts them. The six pairs the request names read 19.0 to 20.0 after the fix
   (`T|Y`, `Z|z`, `E|S`, `L|7` and `r|t` were 0.0; `7|T` was 16.0).
2. **The clamp is horizontal and per bin.** Two outlines in neighbouring bins can be closer than either bin's
   horizontal gap: `T|w` is 8.8 units at Bold, the `w` tucked under the bar.
3. **A kern is interpolated between masters and the profile is not.** `:|4` and `;|4` touch at the middle
   location (wght 550, LEAN 50) only: the kern is -153 at Regular, where the bar of the `4` is above the dot, and
   -31 at Bold, where the heavier bar has come down beside it.

The regenerated list holds 2,233 zero pairs (2,229 measured and the four review zeros): 2,197 kept, 514 dropped,
36 added (prototype). A face that wants 30 units from the generator itself needs a clearance it can set, which is
a new parameter and not part of this change (see "Looked at and not chosen").

### 0.5 The 18 hand pairs the review set

The request asks to keep the 14 non-zero values and the 4 review zeros "unless the measurement shows one no longer
needed". None of the four review zeros is under 30 units in the new measurement, as before, so they stay named
exceptions. The automatic kern each hand pair replaces, per master (Reg, Bold, RegLean, BoldLean), before and with
the fix (prototype):

| Pair | Hand value | Automatic, 0.13.0 | Automatic, with the fix |
|---|---|---|---|
| `r` `r` | -80 | -133, -159, -110, -133 | -113, -133, -91, -103 |
| `E` `O` | -60 | -128, -78, -158, -105 | -111, -78, -139, -102 |
| `c` `l` | -30 | -99, -77, -99, -77 | -102, -78, -102, -78 |
| `c` `b` | -30 | -98, -75, -98, -75 | -102, -76, -102, -76 |
| `c` `h` | -30 | -99, -75, -99, -75 | -102, -76, -102, -76 |
| `c` `k` | -30 | -98, -75, -122, -97 | -102, -76, -125, -98 |
| `c` `i` | -30 | -104, -77, -121, -92 | -103, -81, -123, -94 |
| `C` `:` | -15 | -61, -28, -61, -28 | -65, -37, -65, -37 |
| `$` `1` | -15 | -56, -29, -56, -29 | -55, -32, -55, -32 |
| `v` `1` | -30 | -74, -86, -74, -86 | -78, -79, -78, -79 |
| `1` `2` | +20 | -107, -137, -107, -137 | -90, -79, -90, -79 |
| `s` `t` | -25 | -57, -65, -57, -65 | -48, -26, -48, -26 |
| `r` `)` | -60 | -143, -105, -141, -96 | -146, -104, -142, -97 |
| `t` `'` | -15 | -50, -50, -50, -50 | 0, -37, 0, -37 |
| `2` `.` | 0 | -50 each | 0, -11, 0, -11 |
| `2` `,` | 0 | -50 each | 0, -11, 0, -11 |
| `D` `S` | 0 | -89, -100, -89, -100 | -89, -81, -89, -81 |
| `R` `D` | 0 | -20, -17, -20, -17 | -20, -18, -20, -18 |

No automatic value has come to its hand value, so the plan changes none of the 18. They were set by eye on pages
drawn with the old sidebearings, and the sidebearings under them have moved (`E` by 24 to 33 units). Whether a
value still looks right is the operator's reading (`tiki-hand-pairs-ruling`).

### 0.6 The raster self-check follows the sidebearing, and three builds pass its budget

`build.py` renders every glyph before and after decimation and refuses a build where one pixel differs by more
than `raster.budget.decimation` grey levels (48 in every example). The glyph is rendered where its outline
stands, sidebearing included, so the reading depends on the sub-pixel position the sidebearing gives. The examples
read 38 to 48 on `main`. With the new sidebearings, with outlines whose shape is unchanged (0.2), three builds
read over 48 (prototype):

| Build | Reading | On `main` |
|---|---|---|
| Driftwood example, italic `Regular@80px`, `V` | 51 (the roman `Bold@80px` `exclam` reads 48) | 47 and 48 at most |
| Tiki Terminal, `Bold@80px` and `BoldLean@80px`, `quotedblright` | 55 | 42 at most |
| the swelled test face of `tests/test_cut_step.py` (used by `tests/test_cut_short.py`), `DisplayBold@80px`, `z` | 50 | passes |

The plan raises `raster.budget.decimation` on those three faces to the measured reading plus 3 and writes the
measured reading beside it, which is the rule `references/fallbacks.md` and trap 31 give for a reading that moved
while the outline did not ("a raised budget carries the measured number beside it, never a disabled check"). The
alternative, a smaller `decimation_eps`, is measured under "Looked at and not chosen". The choice is the
operator's to overrule (`spacing-acceptance`, `tiki-hand-pairs-ruling`). A site's own face can hit the same
refusal when it adopts 0.14.0.

### 0.7 Four tests that passed by position, found by the prototype

A full layer 2 run on a scratch clone with a first prototype of the fix (22 min 42 s; 45 failed, 751 passed, 30
skipped, 3 errors; 21 of the failures were the clone's or that prototype's own: no built neutral example, a
`.venv` link, and a prototype line that used `process`) showed four guards whose assertion is not what their docstring says it is. Each is a finding about the test:

- `scripts/tests/test_font.py::test_opening_quotes_lie_inside_their_advance` holds `quotedblright`'s advance to
  the apostrophe's advance plus 1.45 ink widths "within a unit". The ink width comes from coordinates the font
  stores rounded, so it is off by up to 1, the factor makes that 1.45, and two roundings add up to 1 more: two
  whole numbers that can differ by 2. The neutral roman Regular reads 389 against 387 with the fix.
- `tests/test_diff.py::test_diff_renders_every_instance_at_every_size` unpacks every gvar delta of `o` as a pair.
  fontTools leaves a delta it can infer as `None`, and with the new sidebearings the `o` has such deltas.
- `tests/test_skeleton_overrides.py::test_an_override_reaches_every_master_and_nothing_else` demands equal title
  widths and, two lines later, allows every kern pair to move by 1 unit. A title that sets such a pair moves by
  1 ("A Taste of Ethiopia", TextBold, 9,525 against 9,526).
- `scripts/tests/mutate.py`'s `headsink-spacing` expects the text "headSink changed the advance of". With edges
  read, a profile taken from the sunk body no longer moves an advance on the fixture (the wedge's edge covers the
  notch inside the band); it still moves the profile above the x-line, so the next assertion fires and the
  harness reports UNPROVEN.

## 1. The reference implementation

`scripts/gen.js`, a new function placed directly above `var cache = {};` (line 1153):

```js
function binProfile(polys) {
  var minX = Infinity, maxX = -Infinity, Lb = new Array(NB).fill(Infinity), Rb = new Array(NB).fill(-Infinity);
  function put(b, x) { if (b >= 0 && b < NB) { if (x < Lb[b]) Lb[b] = x; if (x > Rb[b]) Rb[b] = x; } }
  polys.forEach(function (p) {
    for (var i = 0; i < p.length; i++) {
      var q = p[i], r = p[(i + 1) % p.length];
      if (q[0] < minX) minX = q[0]; if (q[0] > maxX) maxX = q[0];
      put(binOf(q[1]), q[0]);
      if (q[1] === r[1]) continue;
      var lo = q[1] < r[1] ? q : r, hi = q[1] < r[1] ? r : q;
      for (var j = Math.max(binOf(lo[1]) + 1, 0); j <= NB && BMIN + j * BIN <= hi[1]; j++) {
        var x = lo[0] + (hi[0] - lo[0]) * (BMIN + j * BIN - lo[1]) / (hi[1] - lo[1]);
        put(j - 1, x); put(j, x);
      }
    }
  });
  return { minX: minX, maxX: maxX, L: Lb, R: Rb };
}
```

In `glyph()`, lines 1386 to 1390 (the declaration of `minX, maxX, Lb, Rb` and the `profs.forEach` loop) become one
line:

```js
  var pr = binProfile(profs), minX = pr.minX, maxX = pr.maxX, Lb = pr.L, Rb = pr.R;
```

`module.exports` gains `binProfile: binProfile`.

The exact guarantee, to be written in the function's header comment: `L[b]` and `R[b]` are the least and greatest
x of the outline of the polygons given, inside bin b's band (y from `BMIN + b * BIN` to `BMIN + (b + 1) * BIN`). A
point belongs to the bin `binOf` gives it, so a point on a boundary belongs to the bin above. An edge belongs to
every bin it has length in, and is read there at its two ends inside the band, which are its extremes there
because an edge is straight. `minX` and `maxX` are the extremes over the points. A bin no edge enters stays
`Infinity` and `-Infinity`. It reads the polygons it is given: `glyph()` passes `profs`, which holds a `prof`
body where a stroke has one.

Three properties of this text that the build must keep, each found by measurement:

- **The crossing is computed from the lower end of the edge to the upper**, whichever way the polygon runs.
  `glyph()` flips some polygons and reads a `prof` unflipped, so one edge is walked in both directions. A first
  prototype that interpolated in walking order gave `j` a right profile that differed by one unit in the last
  place (236.49000187937193 against ...96) with `headSink` set, and `tests/test_head_sink.py` compares exactly.
- **Nothing of Node.** The concept pages splice `gen.js` into a browser page. A prototype line that read
  `process.env` failed five Chrome tests with "process is not defined".
- **The text the font suite's mutations replace stays as it is**: `profs.push(it.prof || f.pts);`,
  `var top = UPPERISH.test(key) ? 700 : P.xh, b0 = binOf(0)`, `var top = (a.upper || b.upper) ? 700 : P.xh;`,
  `pairGap(ref, ref, both ? 700 : P.xh).mean`; and the three lines the watches of `references/testing.md` section
  11 edit: `T = 30 + 0.36 * W0`, `c.k[id] = k;` and `v + sh` in the `L:` line of `glyph()`. The new mutation of
  item `font-suite-edge-restatement` replaces `put(j - 1, x); put(j, x);`, so that line stays as written above.

`kern()`, `pairGap()`, `coverage()` and `export.js` do not change: they read `g.L` and `g.R`.

## Code to be changed

### Item `gen-profile-edges`: `scripts/gen.js`

1. Add `binProfile` as in section 1, with a header comment in the file's style: what it is for (the profile sets
   the sidebearings and is what `kern()` reads, so an edge the profile misses is ink two letters can be pushed
   into; issue #33), the exact guarantee of section 1, the lower-to-upper rule and why, and that it runs in the
   browser.
2. Replace the point loop in `glyph()` with the one-line call.
3. Export `binProfile`.
4. The file header (lines 1 to 60) gains item 14, "The spacing profile reads edges (0.14.0)", three or four
   lines: what changed, that every advance and automatic kern can move, that `prof` bodies are still what is
   read where one exists, and that outlines move along x only.
5. Three comments that say the profile reads points become true again: line 1367 (`profs is what the spacing
   profile reads`), lines 1000 to 1002 (the head-sink comment: "the profile reads polygon points and the wedge
   has none along its long right edge"; with edges read the sunk body would still read differently above the
   x-line, which is the reason to state) and the comment above `cutEnds` (line 948) where it gives the reason for
   `prof`.

No other function changes. Acceptance is the four red-green tests of `tests-square-end-red` green, the scope test
green, and layer 4.

### Item `driftwood-raster-budget`: `examples/driftwood/font.json`

`"raster": { "budget": { "decimation": 48, ...` becomes the reading the finished tree gives plus 3 (prototype:
51, so 54), and the file's `$comment` gains one sentence with the measured reading, the glyph, the master and
size, and the reason (0.6): the outlines are 0.13.0's moved along x, and the reading moved with the sub-pixel
position. If the finished tree reads 48 or less on every master and size, the file does not change and the
implementer says so. `union` and `seam` are not touched. The example's `README.md` gains the same sentence.

### Item `tiki-respace`: `examples/tiki-terminal/font.json`

In this order, on the finished generator:

1. `raster.budget.decimation`: the reading plus 3 (prototype: 55 at `Bold@80px` `quotedblright`, so 58), with the
   measured reading in `$comment`, as for Driftwood.
2. The zero list, by the README's recipe. Copy the folder without `out/` to a scratch directory. In the copy set
   `kerning.hand` to the 14 non-zero pairs only (`kerning.space` is a separate key and stays). Build the copy:
   `.venv/bin/python3 scripts/build.py --font <copy>/font.json`. Then
   `.venv/bin/python3 tests/pair_gap.py --font examples/tiki-terminal/font.json --woff2 <copy>/out/TikiTerminal-VF.woff2 --under 30`
   prints the zero pairs as JSON. `kerning.hand` in the face becomes those pairs, the four review zeros
   (`2|.`, `2|,`, `D|S`, `R|D`) and the 14 non-zero values, in the ordering rule the file uses today.
   Prototype: 2,233 zero pairs (514 dropped, 36 added), 3,378 kern pairs written, 72,532 bytes.
3. `$comment`: the sentence about the zero pairs stays true; add that the list was re-measured for 0.14.0.

Do not change a non-zero hand value or drop a review zero. Do not change `decimation_eps`, `kerning.threshold`,
`kerning.set`, a concept or a skeleton. If the new measurement puts one of the 14 non-zero pairs or a pair of
`TIKI-BOLD-PAIRS` (`rr ro er RE EO` at weight 700) under its floor, stop and report the pair and its gap: that
is the operator's value to set.

### Item `version-bump`: `VERSION`, `package.json`, `SKILL.md`, `README.md`, `CHANGELOG.md`

`VERSION` 0.14.0; `package.json` `version`; `SKILL.md` (frontmatter `version:` and the body line "Version
0.13.0"); the `README.md` badge. `CHANGELOG.md` gains `## [0.14.0] — <the day it lands>` with:

- `Font output: changes: ...` in one paragraph: every face rebuilds with other advances and other automatic
  kerns; no outline changes shape (each glyph moves along x); then, per example group, the kern pairs and woff2
  bytes before and after (the table of 0.2, re-measured), the number of glyphs whose advance changed and the
  largest moves, and which examples needed a raised raster budget and by how much.
- **Fixed**: issue #33, with the before and after counts of 0.1, and the limit of 0.3 in one sentence: the fix
  covers the polygons the profile measures, and pairs involving a glyph that reads a `prof` body may still come
  closer than the clearance outside Tiki Terminal, where this release did not measure them.
- **Changed**: sidebearings move with the profile; Tiki Terminal's zero list (count, dropped, added) and why it
  remains (0.4); the three raster budgets (0.6); the four test findings of 0.7; the baseline and the genre
  record.
- **Looked at and not changed**: the entries of "Looked at and not chosen" below, each in two sentences.
- A note for a site that adopts 0.14.0: run `update-check.py` first, expect moved advances and kerns on every
  glyph with a straight end, and expect that the raster self-check can refuse the build at the old budget.

The `## Releases` table gains its row when the tag exists (`release-acceptance`).

## Code to be written

No new shipped code. The new files are test support, listed under "New automated tests" and "Automated tests to
be changed".

## New automated tests

### Support files (item `tests-square-end-red`)

- `tests/edge_profile.py`. `edge_profile(polys)` returns `(L, R)`, two lists of 54 values or `None`: the profile
  the guarantee of section 1 defines, written from the definition and not from `gen.js`. For each edge, for each
  bin from the bin of its lower end to the bin of its upper end, clip the edge to the bin's band; where the
  clipped part has length, take x at its two ends; every point also counts in `floor((y + 260) / 20)`. Header:
  what it is for (an independent reading of the outline, so a test can hold the generator's profile to the
  polygons the generator returns), the exact guarantee, and its limit (it reads `g.polys`, the drawn polygons, so
  it differs from the generator on a glyph whose profile reads a `prof` body; the tests name those glyphs).
- `tests/square_end_probe.js`, two modes, printing JSON:
  - `synthetic GEN CONCEPTS`: adds one key to the live table `G` (`¤`, refused with a non-zero exit when the
    generator already draws it): `[S("M 100 700 L 100 0", "j", "j"), S("M 100 330 L 420 330", "j", "j")]`, a stem
    and a level bar with a square end. Draws it with the first concept of CONCEPTS at mult 1 and 1.5 and prints
    `adv`, `polys`, `L`, `R` per mult.
  - `masters GEN FONT_JSON`: for every master of every group (loaded through the `export.js` beside GEN, with the
    face's skeleton file applied, as `tests/joint_spacing_probe.js` does), for every key the generator draws:
    `adv`, `polys`, `L`, `R`; and the automatic kern of every ordered pair of those keys with the face's
    `kerning.sparse_cap`; with `W`, the group, the master and whether the group is italic. A value that is not
    finite ends the probe with a non-zero exit.
- `tests/test_square_end_spacing.py`, the four tests below. `FONT_DESIGN_SQUARE_SCRIPTS` names another copy of
  `scripts/` to test, for the watches; unset, the real one.

### Item `tests-square-end-red` (red-green): `tests/test_square_end_spacing.py`

Each test's first failing assertion on `main` is the one named. Every assertion before it passes on `main`.

| # | Test | Level | What it holds | Fails first on, before the fix |
|---|---|---|---|---|
| 1 | `test_a_bin_between_the_corners_of_a_square_end_reads_the_end` | one function through its public entry (`glyph()`), on a skeleton made for the case | the synthetic glyph at mult 1 and 1.5, neutral example's first concept: every bin in which the bar's end segment (the two points of polygon 1 at the glyph's greatest x) has length reads that x in `R`, to 1e-6. Before it: the key was free, two polygons were drawn, and at least three bins lie strictly between the two corner bins (so the case is on the page) | `SQUARE-END-BIN:` (prototype: at mult 1 the bins at y 300, 320 and 340 read 361.02, 165.66 and 361.02; the end stands at 410.55 from y 299.70 to 360.30) |
| 2 | `test_the_profile_is_the_outline_read_edge_by_edge` | across functions: `glyph()`'s profile against `glyph()`'s polygons | all four examples, every master: for every glyph outside the `prof` set, `L` and `R` equal `edge_profile(polys)` in all 54 bins, to 1e-6 (same `None`s). Before it: the masters drawn are the ones `font.json` declares, and at least 110 glyphs per master are compared | `PROFILE-EDGES:` (prototype: 9,073 bins on 133 glyphs in Tiki Terminal's Reg) |
| 3 | `test_no_automatic_kern_brings_two_outlines_under_the_clearance` | the data flow from `glyph()` into `kern()` | all four examples, every master, every ordered pair of glyphs outside the `prof` set: with the generator's kern added, the smallest horizontal gap between the two outlines over the bins both have ink in (from `edge_profile`) is at least `14 + 0.05 W - 1e-6`, or the kern is at its cap of 80. Before it: at least 10,000 pairs per master are compared | `KERN-CLEARANCE:` (prototype: 1,948 to 3,604 pairs per Tiki Terminal master, worst -129.1) |
| 4 | `test_square_ended_pairs_do_not_touch_without_the_zero_list` | the whole tool: sources to woff2 (`build.py`), shaped by HarfBuzz, measured as contour distance (`tests/pair_gap.py`) | Tiki Terminal built in a temporary copy with every zero hand pair removed, scanned at limit 12 at the five locations, kern-set pairs only. One `assert`, observed against expected: each location measured at least 18,000 pairs; no pair touches or crosses at the four master locations; at the middle location no pair touches except `:` before `4` and `;` before `4` (cause 3 of 0.4); the pairs `TY`, `Zz`, `ES`, `L7` and `rt` are not under 12 anywhere; at most 60 pairs are under 12 over the five locations (prototype: 38) | `TIKI-SQUARE-ENDS:` (424 pairs touch before the fix) |

The `prof` set of tests 2 and 3: for the three serif examples, `joint_changes.OUTLINES[(example, group)]`; for
Tiki Terminal, `2 4 5 7 Z z e E` and the four accented `e`. The module states the set and why (0.3). A glyph that
gains a `prof` later fails test 2 by name, which is the intended reading.

What the four tests do not hold, to be written in the module header: test 4 sees contour distance at five
locations (not containment, not a location between them); tests 2 and 3 do not cover a glyph that reads a `prof`
body, so in the neutral, Bract and Driftwood examples nothing shows that a pair involving such a glyph keeps the
clearance, and the fix claims the polygons the profile measures only (0.3); test 3 holds a horizontal gap per bin, which is what the generator promises, not a contour distance.

### Item `tests-scope-since-0-13-0` (proof: mutation): `tests/outline_shift_probe.js`, `tests/test_square_end_scope.py`

`test_only_positions_moved_since_0_13_0`, across the whole generator against the previous release. The 0.13.0
generator is `git show b6a1afe:scripts/gen.js` (`GEN_0_13_0 = "b6a1afe"`, the last commit that changed
`scripts/gen.js` before this one), unmodified. For all four examples, every master, every key: the two generators
agree on whether the glyph is drawn, on the number of polygons and of points, on `runs`, `sig`, `minw` and
`minwStroke`; and every point of the new glyph is the old point with one x shift per glyph (the shift of its
first point) and the same y, to 1e-6. The probe counts what it compared, and the test holds the count (every
master of every group, 131 glyphs or more each). Marker `SCOPE-0-13-0:`. `FONT_DESIGN_SQUARE_SCRIPTS` as above.

It pins behaviour that already holds: on `main` the two generators are the same file, and after the fix only the
shift differs (0.2). It is the proof the baseline's `supersedes` entry names for "nothing else moved". It says
nothing about advances, profiles or kerns, which move by design.

Proof by mutation, applied to `scripts/gen.js` as it is before the fix (the line is not touched by the fix): see
"Verification".

## Automated tests to be changed

### Item `font-suite-edge-restatement`: `scripts/tests/test_font.py`, `scripts/tests/mutate.py`

The font suite restates the spacing rule from the output polygons (`band_profile`, `restate_sidebearing`,
`restate_kern`). With the fix its point-reading restatement disagrees with the generator: on the neutral example
the `o` left sidebearing reads 48.471 against 48.283, and the uncapped `.|v` kern -70.956 against -70.422, both
over the 0.05 the tests allow (prototype).

1. `band_profile` reads edges, by the definition of section 1, written as a clip per bin (the same definition as
   `tests/edge_profile.py`; the suite is a template a project copies, so it carries its own copy). Its docstring
   states the guarantee. Prototype: with this change `test_xh_sets_the_spacing_band` and
   `test_the_restated_kern_rule_honours_sparse_cap` pass on the neutral example and the mutations `xh-band-500`
   and `xh-kern-band-500` are RED again.
2. A new suite test, `test_the_spacing_profile_reads_the_edge_of_a_square_end`: the synthetic stem and bar of test
   1 above, drawn with the project's first concept at mult 1. The right sidebearing (`adv` less the greatest x)
   equals `max(8, T - mR / 2)` restated with the edge-reading `band_profile` within 0.05, and differs from the
   same formula over a point-only profile by more than 0.5 (so the fixture can see the difference; prototype:
   the advance is 436.55 with edges and 432.57 without at mult 1 on the neutral concept). The point-only profile
   is a local helper of that test. A project whose generator already draws `¤` skips with the reason.
3. `mutate.py`, new mutation `profile-points-only: the spacing profile reads polygon points again`, target the
   new test, `h.rep(GEN, "put(j - 1, x); put(j, x);", "")`, `expect="the right sidebearing of the square-ended bar"`
   (the new test's message must contain that text).
4. `mutate.py`, `headsink-spacing`: `expect` becomes `"headSink changed the spacing profile of"` (0.7). The suite
   test's assertion order does not change.
5. `test_opening_quotes_lie_inside_their_advance`: at a master the `quotedblright` rule allows 2 units, with the
   arithmetic of 0.7 in the docstring in place of "within a unit". The bearing tolerances (1 at a master, 2 at an
   intermediate) do not change. Watched red again under Q3 of its docstring (the opening rule applied to
   `quotedblright` too), by hand on a copy.

The suite on Tiki Terminal (`tests/test_tiki_terminal.py` test 7) still deselects exactly six tests; the pass
count in `references/testing.md` section 14 (M7: `64 passed`) moves by one.

### Item `tests-since-revision`: `tests/old_generator.py` and six test files

Tests in six files compare this tree with an older generator read from git: `tests/test_r_leg_join.py` (0.4.0,
`598044b`), `tests/test_weight_decisions.py` (0.5.0, `5d0b29f`, two tests), `tests/test_serif_joints.py` and
`tests/test_joint_spacing.py` (0.9.0, `dae7a54`), `tests/test_cut_reach.py` (0.10.0, `d9974f3`, two tests) and
`tests/test_wonk_default.py` (0.11.0, `4efcca7`). Each says "nothing but X changed since that release", and with
the fix every advance, profile and kern differs from every older release. Seven of those tests fail
(prototype). An eighth, `tests/test_cut_reach.py::test_a_moved_cut_end_moves_the_spacing_with_its_outline`,
would pass for the wrong reason: it asks that enough
advances differ from 0.10.0's, and now all do.

They stay, with the old generator given the shipped edge reader, so each still holds what it held: what changed
since that release apart from the way the profile is read.

- `tests/old_generator.py`, new: `read_edges(path, gen=None)` rewrites an older `gen.js` in place. It takes the
  text of the shipped function by running it (`node -e` printing `require(gen).binProfile.toString()`, where
  `gen` is the generator under test), and replaces the older file's point loop (the declaration of
  `minX, maxX, Lb, Rb` and the `polys.forEach` or `profs.forEach` loop, five lines, the same in all six
  revisions apart from that one name) with a call of that function on the same list. It asserts the loop was
  found exactly once and that the function text starts `function binProfile(`. Header: what it is for, and the
  exact claim: the comparison then holds everything but the reader, and a defect inside `binProfile` is on both
  sides, so these tests cannot see it (`tests/test_square_end_spacing.py` holds the reader).
- Each of the six files calls `read_edges` on the old `gen.js` it wrote (in `tests/test_weight_decisions.py`, on
  `scripts/gen.js` of the tree `git archive` unpacked). Docstrings and module headers say so.
- `tests/test_weight_decisions.py::old_tree` also copies the working tree's `raster` setting into the old tree's
  `examples/*/font.json`: the old tree's Driftwood build is otherwise refused at the old budget (0.6).

Prototype, with these edits on a scratch clone: `tests/test_cut_reach.py`, `tests/test_wonk_default.py`,
`tests/test_joint_spacing.py`, `tests/test_r_leg_join.py` and `tests/test_serif_joints.py` pass whole, and
`tests/test_weight_decisions.py` passes except the one test that builds the old tree's Driftwood, which the
`raster` copy is for (not run by the planner). Each changed guard is watched red again under the mutation its
docstring names (for `tests/test_joint_spacing.py`, W11, W12 and W14 of `references/testing.md` section 11), and
the results go in `references/testing.md`.

### Item `tests-measured-literals`: four test files

- `tests/test_schemas_and_concepts.py::test_sparse_cap_null_lets_a_sparse_pair_pass_minus_fifty`: Bract's
  uncapped Bold `.|Y` is -147 with the fix (was -149; `-|S` stays -170). The literal and the docstring take the
  value the finished tree gives. Read `test_the_kern_cache_keys_on_the_cap` and
  `test_a_numeric_sparse_cap_reaches_the_exported_kerns` for the same two figures in prose.
- `tests/test_skeleton_overrides.py::test_an_override_reaches_every_master_and_nothing_else`: the title assertion
  becomes exact arithmetic in place of equality: lay each title from the export's own advances, kerns and word
  space, assert that this lay reproduces `titles` on both exports (so the lay can observe), then assert that each
  title's difference between the two exports equals the sum, over the title's pairs, of the differences of their
  kerns. `space` stays equal. The kern bound of 1 unit stays.
- `tests/test_cut_step.py::make_swelled_face`: `relax()` also sets `raster.budget.decimation` to the reading plus
  3 (prototype: 50 at `DisplayBold@80px` `z`, so 53), and the docstring gains the reading beside the two it
  already gives. `tests/test_cut_short.py` uses that face and needs no change.
- `tests/test_diff.py::test_diff_renders_every_instance_at_every_size`: a `None` delta is filled before 60 is
  added (fontTools `iup_delta` over the glyph's contours, or the equivalent), so the edit moves every point of
  the `o`.

Each changed guard is watched red again under the mutation its docstring names.

### Item `tests-tiki-zero-list`: `tests/test_tiki_terminal.py`, `tests/pair_gap.py`

- `tests/test_tiki_terminal.py`: `kern_pairs_at_least_2500` becomes `kern_pairs_at_least_3000` (prototype: 3,378
  written; 0.9 of it, rounded down to a hundred). `zero_pairs_at_least_400`, `BAND_HIGH` 31 and `BAND_LOW` 29 do
  not change: the bands are an operator ruling, and 400 only keeps the subset check from running on an empty
  list. `NONZERO_HAND` and `REVIEW_ZEROS` do not change. The module header and the comment above `REVIEW_ZEROS`
  say what the list is for now (0.4). Prototype: all eight tests pass on the regenerated face.
- `tests/pair_gap.py`: the header's first paragraph says the generator spaces a pair "from a profile of polygon
  points". It becomes the three causes of 0.4.
- Watches, each on a copy of the finished face and restored by `cp` with `shasum -a 256` compared, as
  `references/testing.md` section 14 does: the kern floor (`kerning.threshold` 12 to 60 in `font.json`, or the
  smallest threshold that takes the written pairs under 3,000; expected red on `TIKI-ZERO-LIST:` with
  `kern_pairs_at_least_3000` false); M3b and M3c again on the new list (a zero entry for
  a pair in the `--under 34` list and not the `--under 31` list; the zero entry deleted of a pair in the
  `--under 29` list and not the `--under 12` list); W2 and W3 again (a review zero deleted, a non-zero value
  changed).

### Item `baseline-rebase`: `tests/fixtures/baseline.json`, `tests/test_backward_compat.py`, `tests/baseline_digest.py`, `.github/workflows/record-baseline.yml`

The baseline holds every example to the digests of commit `6302b8a` (0.10.0). This change moves the export and TTF
digests of all five groups by design, so the baseline moves to the commit that carries it, by the two-commit order
of `docs/plan-r-leg.md` section 6.1, exactly as `docs/plan-serif-joint-jags.md` did it. A build agent does not
commit, so it prepares the placeholder state and the operator finishes it (`baseline-record`).

- `tests/fixtures/baseline.json`: `baseline_rev` `"COMMIT_A"`, `baseline_version` `"0.14.0"`, `supersedes`
  `{baseline_rev: "6302b8a", baseline_version: "0.10.0", why: ...}` naming this change and
  `tests/test_square_end_scope.py::test_only_positions_moved_since_0_13_0` as the proof that no outline changed
  shape, and saying that advances and kerns moved on every group; `by_platform_node` holds one entry, `darwin/26`,
  from `.venv/bin/python3 tests/baseline_digest.py --print` on the finished tree. The other four entries are
  removed: they describe 0.10.0's output.
- `tests/test_backward_compat.py`: `BASELINE_REV = "COMMIT_A"`; the module docstring gains the 0.14.0 step.
- `tests/baseline_digest.py`: the header's history sentence gains the 0.14.0 step.
- `.github/workflows/record-baseline.yml`: the two `6302b8a` become `COMMIT_A`.

Known red after this item, by design, until `baseline-record`:
`tests/test_backward_compat.py::test_the_baseline_fixture_exists_and_covers_every_example_group` on "BASELINE_REV
is 'COMMIT_A', not a git sha", and the `record-baseline` test of `tests/test_ci_workflow.py` on the same shape
check. `test_the_0_1_examples_export_and_build_to_the_recorded_digests` must be green on this machine. No digest
is edited by hand: the entry is what `--print` wrote.

## Documentation to be updated

### Item `genre-review-record`: `docs/reviews/genres-0.14.0.md`, `references/genres.md`, `tests/test_genres.py`, `scripts/concepts/content.genres.json`, `templates/concepts.genres.js`

`tests/test_genres.py::test_a_verdict_is_stale_when_the_recipe_outlines_change` goes red for all ten recipes: the
digest covers `g.polys`, and every glyph's polygons stand at a new x. The rule of `references/genres.md` section 6
is a new reading and a new record, not an edited digest.

- `docs/reviews/genres-0.14.0.md`: what was rendered (the three commands of section 6, with the finished
  generator), what was read, the verdict table, and the `json digests` block with `by_node_major` holding node 26
  from `current_digests()`. The reading is targeted at what the change can touch: no outline changed shape
  (`test_only_positions_moved_since_0_13_0`), so for each of the ten recipes the reader reads the spacing of the
  specimen line (letters that touch, a gap that opened beside `E F L T Z z 2 4 5 7`) and whether the recipe still
  reads as its genre. The record says who read it (a model reviewer; say whether it is the implementer), at what
  size, and what the reading cannot show. It replaces `docs/reviews/genres-0.13.0.md` as the record the test
  holds; the older records stay as history.
- `references/genres.md`: the verdict table's dates for the recipes read, and the "Status of the review"
  paragraph.
- `tests/test_genres.py`: `RECORD` and the docstrings that name the record file.
- `scripts/concepts/content.genres.json` and `templates/concepts.genres.js`: the verdict dates they carry, which
  `tests/test_genres.py` holds equal to the table.

Needs Chrome (`scripts/shoot.py`), which `scripts/smoke.sh --full` needs too.

### Item `before-after-record`: `docs/reviews/comparison-0.14.0.md`

The operator asked to be shown a before and after when the work is finished. This item makes it and records what
it is. Nothing it draws is committed (`out/` is ignored).

1. Before: `git archive 0b50003 | tar -x -C out/square-end-spacing/before` (after `mkdir -p`), then build each of
   the four examples with that tree's own `scripts/build.py` and this repository's `.venv` (Bract with
   `--no-requirements`).
2. After: the four examples built from the finished tree (smoke step 2 leaves them in `examples/*/out`).
3. `.venv/bin/python3 scripts/diff.py out/square-end-spacing/diff-<example> --font examples/<example>/font.json --before out/square-end-spacing/before/examples/<example>/out --sizes 40 80`,
   once per example: every title at every named instance, before, after and difference, and the list of values
   that moved.
4. A pair sheet for Tiki Terminal: a scratch copy of its `font.json` under `out/square-end-spacing/pairs/` whose
   `titles` are `7T TY Zz ES L7 rt`, `ET FT LT EZ zz 27`, `RECORDS $12.00` and `Tonight's :4 ;4 Tw`, run through
   `diff.py` with `--before` and `--after` naming the two `out` folders. If `diff.py` needs more of the face
   folder than `font.json`, copy the folder and say so in the record.
5. `docs/reviews/comparison-0.14.0.md`, in the form of `docs/reviews/comparison-0.13.0.md`: what is compared (the
   two generators by sha256, the four examples, the titles and the pair sheet), where the pictures are on the
   machine that built them, the tables of 0.1, 0.2 and 0.5 re-measured on the finished tree, the three raised
   budgets with their readings, and an "Implementer's reading" that states what was measured and, separately,
   what was looked at. It ends with an empty "Operator ruling" heading for `spacing-acceptance` and
   `tiki-hand-pairs-ruling`.

**What the closing session shows the operator.** The tables of step 5 and the pictures of steps 3 and 4: at
least the Tiki Terminal pair sheet at 80 px for Regular and Bold, the largest-change title of each example, and
the Driftwood italic `z`, `Z`, `2` and `7` in a title or a pair line. The 0.13.0 comparison was published as a
private page and its link written into the record; the same is right here, by the session that holds the
pictures.

### Item `docs-generator-traps-testing`: nine documents, then the full smoke run

- `references/generator.md`, section 8: the sidebearing paragraph says what a bin reads (the exact guarantee of
  section 1); the `headSink` paragraph's reason ("the profile reads polygon points") becomes what is true now
  (0.7, last point); the `prof` paragraph keeps its guarantee and says it is now a statement about edges, with
  the three bounded figures of 0.3; "which keeps a pair from closing under the clearance where the profile has a
  point to read" becomes the clamp's exact promise (a horizontal gap, per 20-unit bin, at each master, for the
  polygons the profile reads); the paragraph "The clamp's exact limit (found on Tiki Terminal, 2026-11-25)" is
  rewritten as history plus the three causes that remain (0.4), without the sentence "it needs an opt-in or a
  version". The same paragraph states the limit of 0.3: the clamp holds for the polygons the profile reads, and a
  pair involving a `prof` glyph may come closer than the clearance outside Tiki Terminal. The Bract figures `.|Y` -102 and -149 in the kerning paragraph take the finished tree's values.
  Section 9 (the italic band) gains one sentence: the band now sees the end of a sheared bar.
- `references/traps.md`: trap 47, "automatic kerns pull square stroke ends together until the outlines touch",
  with symptom, cause, detection (`tests/pair_gap.py`), the guard (`tests/test_square_end_spacing.py`) and where
  it bit (Tiki Terminal, 424 pairs). The trap states the limit of 0.3: the fix covers the polygons the profile
  measures, and pairs involving a `prof` glyph may still come closer than the clearance outside Tiki Terminal. The contents line and the title's count follow the file's rule. Trap 31
  gains a clause: the reading also moves with the sidebearing (0.6).
- `references/testing.md`: a new section 16, "The square-end spacing guards (0.14.0)": the five new tests with
  their markers, what the red run proved, the mutation of the scope test, every watch of the changed guards with
  its result, the four findings of 0.7 as findings about tests, and what the tests cannot see. Section 2 (the
  font suite, test by test) gains the new suite test and the changed tolerance. Section 5's mutation count gains
  one. Section 10 says what `headsink-spacing` now proves. Section 11 says the 0.9.0 reference reads edges.
  Section 14 says the kern floor is 3,000, repeats the watches on the new list, and corrects the stale "scanned
  at 17 and 15" in its table to 31 and 29.
- `examples/tiki-terminal/README.md`: **Status** (the tests it passes, 0.14.0); **Numbers** (kern pairs written
  and before the zero pairs, woff2 bytes, the build date and skill version, the raster reading and budget);
  **Spacing** rewritten: what the generator reads now, the before and after counts, why the list remains (the
  three causes), the new count with dropped and added, the recipe (unchanged but for the budget), and no
  sentence that says to drop the list. The four review zeros and the fourteen values stay as written.
- `examples/bract/README.md`: "103 to 144 of the 4,100 kern values", "the same 4,100 pairs" and "4,100 kern
  pairs" are measured again or dated to 0.13.0 with the 0.14.0 figure beside them (prototype: 4,029 pairs).
- `examples/driftwood/README.md`: the kern pair counts (prototype: 4,237 and 4,794), and the budget sentence of
  `driftwood-raster-budget`.
- `docs/plan-tiki-terminal.md`: one dated line under the title: since 0.14.0 the generator reads edges, the zero
  list was re-measured, see `docs/plan-square-end-spacing.md`. The body is history and stays.
- `docs/plan-square-end-spacing.md`: this plan, released, with an "As built" section at the top that lists every
  departure and every prototype figure that the finished tree changed.
- `CLAUDE.md`: the layer 2 test count and file count (`pytest --co -q`), and the duration of this run's
  `scripts/smoke.sh --full` with its date.

The item's verification ends with the full `bash scripts/smoke.sh --full` run, so it comes last.

## Looked at and not chosen

- **Read only long segments** (a segment that crosses two or more bin boundaries), leaving sampled edges as they
  are. Prototype: 43 to 83 glyph profiles change per serif master in place of all 131, and 2,061 to 8,794 ordered
  pairs per master change their rounded kern in place of 4,159 to 10,172; Tiki Terminal reads 3 touching, 39
  under 12 and 2,257 under 30. Not chosen: a bin then holds the exact extreme for some edges and the nearest
  sample for others, so the guarantee cannot be stated in one sentence and the independent restatement would
  have to copy the rule. The large moves of 0.2 are the same either way.
- **Read edges for the kern only and keep the point profile for sidebearings.** Advances would not move. Not
  chosen: the request asks that the profile read every edge, the sidebearing has the same reading error, and two
  profiles per glyph is a second thing to keep true. If the operator wants the shipped faces' advances held, this
  is the alternative to ask for.
- **An opt-in key** (`font.json` or a concept), so a face without it builds as 0.13.0. Not chosen: the issue and
  the request choose a version over an opt-in, and the default would stay wrong for the next face with square
  ends.
- **Drop `prof`** and read the drawn polygon everywhere. With edges read, the reasons 0.9.0 and 0.10.0 gave for
  `prof` are weaker (0.7, last point). It would move more advances and retire guards; a separate change.
- **A smaller `decimation_eps` in place of a raised raster budget.** Prototype: the Driftwood example passes at
  0.75 (readings 43 and 40; 46,716 and 45,344 bytes against 44,316 and 43,112); Tiki Terminal reads 47 at 0.75
  and 44 at 0.6 and 0.5 (75,828, 78,904 and 81,516 bytes against 72,532 with the list regenerated at eps 1). Not
  chosen: it changes the shape of every decimated outline and costs 5 to 11 percent of the file to answer a
  reading that moved while the outline did not.
- **A raster self-check that does not depend on the sidebearing** (render each glyph from a fixed left edge).
  That is a `build.py` change to a check on every face, with readings nobody has measured. Worth an issue.
- **Measure the final kerned contour gaps of pairs involving `prof` glyphs** in the neutral, Bract and Driftwood
  examples, at the masters and one intermediate location. Not done here: it needs a contour-gap scan over about
  8,000 pairs per master of those examples that no tool of this repository runs, and the outcome could be a
  second spacing change. This plan states the limit instead (0.3). Worth an issue.
- **A clearance the face can set** (`kerning.min_clear` or the like), so Tiki Terminal asks for 30 units and its
  zero list shrinks to the pairs of causes 2 and 3. A new parameter. Worth an issue.

## Work items

| id | title | kind | files | verifiable_by |
|---|---|---|---|---|
| `tests-square-end-red` | Write the four tests that fail on main because a square stroke end is missing from the spacing profile. | test-new | tests/edge_profile.py, tests/square_end_probe.js, tests/test_square_end_spacing.py | agent |
| `tests-scope-since-0-13-0` | Write the test that holds every outline to its 0.13.0 shape, moved along x only. | test-new | tests/outline_shift_probe.js, tests/test_square_end_scope.py | agent |
| `gen-profile-edges` | Make the spacing profile read every edge of the polygons it measures. | code-change | scripts/gen.js | agent |
| `font-suite-edge-restatement` | Make the font suite restate the profile from edges, add its square-end test and mutation, and correct two guards the change exposed. | test-change | scripts/tests/test_font.py, scripts/tests/mutate.py | agent |
| `tests-since-revision` | Give the older generators the shipped edge reader in the six tests that compare this tree with an earlier release. | test-change | tests/old_generator.py, tests/test_r_leg_join.py, tests/test_weight_decisions.py, tests/test_serif_joints.py, tests/test_joint_spacing.py, tests/test_cut_reach.py, tests/test_wonk_default.py | agent |
| `driftwood-raster-budget` | Raise the Driftwood example's decimation raster budget to its measured reading plus 3 and record the reading. | code-change | examples/driftwood/font.json | agent |
| `tests-measured-literals` | Update one measured kern literal, one fixture budget and two assertions that held only at the old glyph positions. | test-change | tests/test_schemas_and_concepts.py, tests/test_skeleton_overrides.py, tests/test_cut_step.py, tests/test_diff.py | agent |
| `tiki-respace` | Re-measure Tiki Terminal's zero-kern list on the fixed generator and raise its decimation raster budget. | code-change | examples/tiki-terminal/font.json | agent |
| `tests-tiki-zero-list` | Move the Tiki Terminal kern floor to the new build and say in the gap helper what the zero list is for now. | test-change | tests/test_tiki_terminal.py, tests/pair_gap.py | agent |
| `version-bump` | Bump the version to 0.14.0 and write the changelog entry with its font-output line. | code-change | VERSION, package.json, SKILL.md, README.md, CHANGELOG.md | agent |
| `baseline-rebase` | Move the compatibility baseline to this change with the commit placeholder and this machine's digests. | test-change | tests/fixtures/baseline.json, tests/test_backward_compat.py, tests/baseline_digest.py, .github/workflows/record-baseline.yml | agent |
| `genre-review-record` | Re-read the ten genre recipes for spacing and write the new review record with node 26 digests. | doc-change | docs/reviews/genres-0.14.0.md, references/genres.md, tests/test_genres.py, scripts/concepts/content.genres.json, templates/concepts.genres.js | agent |
| `before-after-record` | Build the four examples before and after, draw the comparison and write its record. | doc-change | docs/reviews/comparison-0.14.0.md | agent |
| `docs-generator-traps-testing` | Update the generator reference, the traps, the testing log, three example READMEs, the released plans and the test count, then run the full smoke check last. | doc-change | references/generator.md, references/traps.md, references/testing.md, examples/tiki-terminal/README.md, examples/bract/README.md, examples/driftwood/README.md, docs/plan-tiki-terminal.md, docs/plan-square-end-spacing.md, CLAUDE.md | agent |
| `spacing-acceptance` | The operator reads the before and after of the four examples and accepts or rejects the new advances, kerns and raster budgets. | live-acceptance | | operator |
| `tiki-hand-pairs-ruling` | The operator rules on Tiki Terminal's fourteen hand values, four review zeros and remaining zero list on the new sidebearings. | live-acceptance | | operator |
| `baseline-record` | The operator commits, records the baseline under the script guard and merges the entries CI records. | live-acceptance | | operator |
| `genre-review-acceptance` | The operator rules on the genre re-read and adds the node 20 and 22 digests from CI. | live-acceptance | | operator |
| `release-acceptance` | The operator runs CI by hand on the branch, merges, and tags v0.14.0. | live-acceptance | | operator |

Order: the two test items; `gen-profile-edges`; `font-suite-edge-restatement`; `tests-since-revision`;
`driftwood-raster-budget`; `tests-measured-literals`; `tiki-respace`; `tests-tiki-zero-list`; `version-bump`;
`baseline-rebase`, `genre-review-record` and `before-after-record` (all three need the final generator and the
final examples); `docs-generator-traps-testing`, whose verification ends with `bash scripts/smoke.sh --full`.

## Verification

Layers are those of `CLAUDE.md`. The change touches what draws a glyph, so layer 4 applies, and it is a release,
so `--full`. Every Python command spells `.venv/bin/python3`.

### Per work item

- **`tests-square-end-red`** (agent). Red phase, on `main`'s `scripts/gen.js`:
  `.venv/bin/python3 -m pytest tests/test_square_end_spacing.py -q`. All four fail, each on its marker:
  `SQUARE-END-BIN:`, `PROFILE-EDGES:`, `KERN-CLEARANCE:`, `TIKI-SQUARE-ENDS:`. A test that fails on an earlier
  assertion, or errors, is not red. Green after `gen-profile-edges` (test 4 after `tiki-respace` as well, because
  it builds the face). The red run proves each test sees the fix absent. After green, two watches by hand on a
  copy of `scripts/` named by `FONT_DESIGN_SQUARE_SCRIPTS`, chosen as weaker changes than the fix reversed:
  (a) in `binProfile`, `put(j - 1, x); put(j, x);` becomes `put(j, x);` (an edge is read in the bin above each
  boundary and not in the bin below). Expected: tests 2 and 3 red on their markers. Test 1 is expected to stay
  green, because its bar end is plumb and reads the same x from either side of a boundary; it sees an edge that
  is not read at all, which the red run proved, and nothing finer. (b) in `glyph()`, `binProfile(profs)` becomes
  `binProfile(polys)` (the call site passes the drawn polygons, so a `prof` body is ignored). Expected: tests 1
  to 4 stay green, because they leave the `prof` glyphs out, and `tests/test_joint_spacing.py` goes red at
  `SPACING-FROZEN:` (run it with `FONT_DESIGN_JOINT_SCRIPTS` naming the same copy). Record what each watch
  showed in `references/testing.md` section 16. A result other than the expected one is a finding about the
  test, to report and not to explain away.
- **`tests-scope-since-0-13-0`** (agent, proof: mutation). The test passes when written. The mutation, one edit
  of `scripts/gen.js` (the only file it touches), in `glyph()`: the line

  `    polys: polys.map(function (p) { return p.map(function (q) { return [q[0] + sh, q[1]]; }); }),`

  becomes

  `    polys: polys.map(function (p) { return p.map(function (q) { return [q[0] + sh + (q[1] > 400 ? 0.001 : 0), q[1]]; }); }),`

  The replacement must apply exactly once. No rebuild or restamp is needed: the test runs the generator in node.
  Then `.venv/bin/python3 -m pytest tests/test_square_end_scope.py -q` must fail on `SCOPE-0-13-0:` (every glyph
  with points on both sides of y 400 is sheared by a thousandth of a unit, which is a change of shape and not a
  shift). Restore `scripts/gen.js` by digest and run the test green again.
- **`gen-profile-edges`** (agent). `npm run check` and `npm run lint:js`;
  `.venv/bin/python3 -m pytest tests/test_square_end_spacing.py tests/test_square_end_scope.py tests/test_head_sink.py -q`
  (the first file's test 4 waits for `tiki-respace`). The layer 4 run is at the end.
- **`font-suite-edge-restatement`** (agent). Build the neutral example with statics
  (`.venv/bin/python3 scripts/build.py --font examples/neutral/font.json --static examples/neutral/out/static`),
  then the suite on it (`scripts/smoke.sh` step 4's command) with 0 failed, then
  `.venv/bin/python3 scripts/tests/mutate.py --font examples/neutral/font.json --requirements examples/neutral/requirements.json --static-dir examples/neutral/out/static --only profile-points --only headsink --only xh-`:
  every one RED, 0 problems. Q3 by hand for the quote tolerance.
- **`tests-since-revision`** (agent).
  `.venv/bin/python3 -m pytest tests/test_r_leg_join.py tests/test_weight_decisions.py tests/test_serif_joints.py tests/test_joint_spacing.py tests/test_cut_reach.py tests/test_wonk_default.py -q`
  green (after `driftwood-raster-budget` for the two tests that build Driftwood), and the named watch of each
  changed guard red.
- **`driftwood-raster-budget`** (agent). `.venv/bin/python3 scripts/build.py --font examples/driftwood/font.json`
  exits 0; the reading in `out/manifest.json` (`raster_max_diff.decimation`) is the number written in
  `$comment`; `.venv/bin/python3 -m pytest tests/test_schemas_and_concepts.py tests/test_diff.py tests/test_head_sink.py -q`
  after `tests-measured-literals`.
- **`tests-measured-literals`** (agent). The four files green, and each changed guard watched red under its
  docstring's mutation.
- **`tiki-respace`** (agent). `scripts/build.py --font examples/tiki-terminal/font.json` and `--check` exit 0;
  `tests/pair_gap.py --font examples/tiki-terminal/font.json --under 12` prints `{}`; the FontBakery gate
  (`README.md` command) reports 0 unaccepted.
- **`tests-tiki-zero-list`** (agent). `.venv/bin/python3 -m pytest tests/test_tiki_terminal.py -q`: 8 passed; the
  five watches listed in the item, each restored by digest.
- **`version-bump`** (agent). `.venv/bin/python3 -m pytest tests/test_versions_and_skill.py tests/test_docs_commands.py tests/test_hygiene.py -q`.
- **`baseline-rebase`** (agent). `.venv/bin/python3 -m pytest tests/test_backward_compat.py tests/test_ci_workflow.py -q`:
  exactly the two known-red tests fail, on the `COMMIT_A` shape check; the digest test is green on this machine.
- **`genre-review-record`** (agent). `.venv/bin/python3 -m pytest tests/test_genres.py -q` green on node 26.
- **`before-after-record`** (agent). The four `diff.md` files and the pair sheet exist under
  `out/square-end-spacing/`; `git status --short` shows nothing under `out/`;
  `tests/test_docs_commands.py` and `tests/test_hygiene.py` green.
- **`docs-generator-traps-testing`** (agent). `tests/test_docs_commands.py`, `tests/test_hygiene.py`,
  `tests/test_versions_and_skill.py`; then `bash scripts/smoke.sh --full`. Expected: steps 1 to 6 pass (step 5
  with one mutation more than before, every one RED); step 7 stops on exactly the two known-red baseline tests
  and no other; then `bash scripts/smoke.sh --full --from 8` passes steps 8 to 11. Any other failure is a
  finding to fix or to report, never to relax. Time the run and write the figure in `CLAUDE.md`.

A failure in layer 2 that this plan does not name is handled by one rule: a literal that is a measured advance,
kern, width or count takes the finished tree's value, with the old value in the commit message; an assertion's
kind is never loosened to pass; anything else stops for the operator.

### Operator items, and what each needs

- **`spacing-acceptance`** (accepts `gen-profile-edges`), operator. Needs a person's judgment of spacing at
  display sizes. The pictures and tables of `before-after-record`. Decisions: accept the new advances and kerns
  on the three serif examples, whose parameters are copies of two shipped faces (the italic `z`, `Z`, `2`, `7`
  widen by 14 to 77 units; `E` by 3.5 to 21); or ask for the kern-only alternative; and accept the raised raster
  budgets on the Driftwood example and the swelled test face, or ask for a smaller `decimation_eps`. Adoption in
  movingavg-website and hop-safari is a separate step per site and is not part of this change.
- **`tiki-hand-pairs-ruling`** (accepts `tiki-respace`), operator. Needs a person's judgment. The table of 0.5
  re-measured, and the Tiki Terminal pair sheet and titles. Decisions: keep or change each of the 14 non-zero
  values and 4 review zeros on the new sidebearings; accept that the zero list stays at about 2,233 pairs under
  the 30-unit rule; accept the raised raster budget (58, reading 55) or ask for a smaller `decimation_eps`. The
  open `spacing-review` item of `docs/plan-tiki-terminal.md` now applies to this build.
- **`baseline-record`** (accepts `baseline-rebase`), operator. Needs a commit and GitHub Actions. Commit A (the
  change with the placeholder); replace `COMMIT_A` with A's short sha in the three files;
  `.venv/bin/python3 tests/baseline_digest.py --record --rev <A>`; commit B; push; the `record-baseline` workflow
  records the Linux and the node 20 and 22 entries from a worktree at A;
  `tests/baseline_digest.py --merge` each artifact; commit C.
- **`genre-review-acceptance`** (accepts `genre-review-record`), operator. Needs a ruling that a spacing-only
  re-read is enough, and the node 20 and 22 genre digests from the same workflow run added under
  `by_node_major`.
- **`release-acceptance`** (accepts `version-bump`), operator. Needs GitHub credentials:
  `gh workflow run ci.yml --ref feature/square-end-spacing` (layer 5), the merge, the tag `v0.14.0` on the first
  `main` commit that carries it, and the `## Releases` row. Issue #33 closes with the merge. Two follow-up issues
  are suggested under "Looked at and not chosen" and are the operator's to file.

### Risks the reviewer should weigh

1. **This is a respacing of every face, not a kern fix** (0.2). The request accepts changes to the examples; the
   size of the italic moves is larger than its wording suggests. `spacing-acceptance` exists for that.
2. **The raster readings are this machine's.** Linux reads other values (trap 31). A raised budget of reading
   plus 3 can still be passed on a CI leg, on these faces or on the neutral and Bract examples, which read 44 and
   41 here. That shows in layer 5 and is handled the same way, with the leg's reading written beside the budget.
3. **Two tests are red by design at the end of the build** (`baseline-rebase`), so `smoke.sh --full` needs
   `--from 8` for its Chrome steps. That repeats 0.10.0's procedure.
4. **The since-revision tests share the reader with the code under test** by construction. A defect in
   `binProfile` is invisible to them and is held by `tests/test_square_end_spacing.py` alone, with one hand watch
   beyond the red run.
5. **Test 4 names two pairs that may touch** (`:|4`, `;|4`) and bounds the rest at 60 under 12 units. A later
   change that moves a third pair to touch at the middle location fails it; that is intended, and the remedy is
   to look at the pair, not to add it to the set.
6. **The prototype did not run** the old-tree Driftwood build of `tests/test_weight_decisions.py` with the
   `raster` copy, the new suite test and its mutation, the title arithmetic, the `None` delta fill, the genre
   page, or `smoke.sh`. Everything else in "Automated tests to be changed" was run on a scratch clone.

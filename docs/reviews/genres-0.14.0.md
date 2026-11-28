# Genre render review, 2026-11-27 (the re-read after the spacing profile began to read every edge, 0.14.0)

WHAT IT'S FOR: the record behind the dated verdicts in `references/genres.md`, replacing `docs/reviews/genres-0.13.0.md` as the one
`tests/test_genres.py` holds the recipes to. The 0.14.0 change (`docs/plan-square-end-spacing.md`, issue #33) makes the spacing profile read the
edges of the polygons it measures, so every glyph's advance can change and every glyph's outline stands at a new x (no outline changes shape:
`tests/test_square_end_scope.py::test_only_positions_moved_since_0_13_0`). The outline digest covers `g.polys`, so all ten recipes' digests moved
(10 of 10 differ from the 0.13.0 record's node 26 values). The rule in `genres.md` section 6 is that a stale digest means a new
reading and a new record, not an edited digest. The earlier records stay as history. This record says what was read, what was concluded per
recipe, and the digests of the outlines as drawn now.

## What was reviewed

- The page built by `node scripts/concepts/build-page.js --template round1 --concepts templates/concepts.genres.js --content <content file>` with
  `scripts/gen.js` as 0.14.0 draws it, served with the built neutral Sampler beside it (`cp examples/neutral/out/Sampler-VF.woff2 <pages>/fonts/`), and shot by
  `scripts/shoot.py` at 1280 px, 1x, `--height 16000 --dump-dom --family Sampler --font-url /fonts/Sampler-VF.woff2`, in headless Chrome 158. The DOM probe reported
  `bad 0`. The screenshots are not kept in the repository.
- The page's own specimen line does not set the keys the change moves most. The reading used a scratch copy of `content.genres.json` (not in the repository) whose
  lineup text was `EFLTZ zz 2457 TY ES L7 rt HEFT Bracket's Last Stand 1234567890`. That covers `E F L T Z z 2 4 5 7`, the pairs `TY`, `ES`, `L7` and `rt`, and a word and a
  numeral run. Weight was Regular (mult 1) only.
- Read by one model reviewer (the implementer, not a fresh reviewer), on 2026-11-27, all ten recipes. The reading is targeted at what the change can touch: no outline
  changed shape, so for each recipe it looked for letters that touch or nearly touch, and for a gap that opened beside `E F L T Z z 2 4 5 7`, and asked whether the recipe still
  reads as its genre.
- What was seen: in all ten lineup rows no two letters touch, including `TY`, `ES`, `L7`, `rt`, `HEFT` and `zz`. The `E`, `F`, `L`, `T` and `Z` sit with a visibly open right
  side in every recipe, a little more than a reader of the 0.13.0 pages would remember (the advance of `E` grew by up to 21.0 units in the neutral roman and up to 33.2 in Tiki Terminal, per
  `docs/reviews/comparison-0.14.0.md`; the recipes themselves were not measured), and the specimen line still reads as even. `L7` and `rt` are the tightest pairs in the grotesque, geometric and reverse rows and still show a
  gap. No recipe reads as another genre because of spacing. The defects already named in `genres.md` section 7 (hooked terminals, accent weight, the lump in the reverse recipe's
  bowls) are unchanged by this reading.
- Limits of the reading: one reviewer, who is the implementer; Regular only (Medium and Bold were not rendered); one pass at 1x, so a gap under about 1 px could be missed; the lineup
  text is one line per recipe and does not set every key. It cannot show the italic, the multiplier 1.65 or a pair outside the line. The kern clearance is held by
  measurement in `tests/test_square_end_spacing.py`, which this reading does not replace.
- The reading changed no verdict word. Every verdict keeps its word and takes the date of this reading; the text of each verdict is unchanged, except one stale clause: the records since 2026-11-16 said the `scotch` italic "is refused", which has been false since 0.7.0 (`references/genres.md`, section 4); this record states what is true (Impasse review of 0.14.0, F006).
- Operator ruling (`genre-review-acceptance`): not asked as a separate question. On 2026-11-28 the operator approved recording the baseline and merging 0.14.0, and the node 20 and 22 digests were added from the `record-baseline` run named under the digests. Whether a spacing-only re-read at Regular is enough was not ruled on by itself.

## Verdicts

| recipe | verdict | date | what was seen |
|---|---|---|---|
| didone | partly | 2026-11-27 | Moderate contrast because of the hairline floor, and equal-weight diagonals on A V W M N v w x y, so it reads as a light modern, not a Didone. The diagonals need an expansion model, which is out of scope |
| fatface | no | 2026-11-27 | Stems are about 1/6 of the cap height even at the Bold; W past its range cannot reach 1/3-cap stems without collapsing the counters. It needs new shapes |
| scotch | reaches | 2026-11-27 | A near-twin of the Didone at these sizes; the bracket and the a terminal are what differ. Also shipped and reviewed as Bract's foil on hopsafari.com (2026-11-15). Its italic exports since 0.7.0 and is built and self-checked, not reviewed (`references/genres.md`, section 4) |
| clarendon | no | 2026-11-27 | The serifs are short pointed wedges, not square bracketed slabs, so it reads as a wedge serif. A longer serifLen with serifGrow 0 might fix it; untested. Rendering defects: section 7 |
| slab | reaches | 2026-11-27 | Square unbracketed slabs at stem weight, low contrast, in Rockwell or Memphis proportion. Rendering defects: section 7 |
| grot | partly | 2026-11-27 | A monoline neo-grotesque with level-cut joints and a straight-leg R; the double-storey g with its sharp ear and the hooked a read humanist, which needs skeleton work. Seen after the cut default was fixed (section 7). The cut terminals were re-read on 2026-11-25 after 0.13.0 placed the shortened corner on the stroke's own edge: no spike and no step at the corner on t, r, f and J, but the terminals of f, r and t end in a small hook or beak, more at Bold (section 7) |
| geometric | no | 2026-11-27 | A wide humanist sans, not Futura-like: it needs a circular O, a single-storey a and pointed apexes, all unbuilt. The cut terminals were re-read on 2026-11-25 after 0.13.0 placed the shortened corner on the stroke's own edge: no spike and no step at the corner on t, r and f, but the terminals end in a small hook or beak, more at Bold (section 7) |
| reverse | partly | 2026-11-27 | Reverse contrast, but light, at typewriter weight; a larger W and a lower thin might reach a French Clarendon (untested). Rendering defects, and a lump where the bowls of P, B and R meet the thin stem: section 7 |
| opsz-text | reaches | 2026-11-27 | As a pair: a wider, looser text cut with a taller x-height beside a narrower, higher-contrast display cut. The display cut is close to the Didone |
| opsz-display | reaches | 2026-11-27 | As a pair: a wider, looser text cut with a taller x-height beside a narrower, higher-contrast display cut. The display cut is close to the Didone |

## Outline digests

For each recipe: sha256 over `[mult, key, polygons]` for every key of `G` in sorted order, roman, mult 1, 1.25 then 1.5, each coordinate rounded to 0.01, as
`tests/test_genres.py::current_digests()` computes it, from `scripts/gen.js` as 0.14.0 draws. All ten differ from the 0.13.0 record's. The node 26 digests
come from `current_digests()` under node 26 (26.13.1, darwin) on this machine. The node 20 and 22 digests come from the `record-baseline` workflow run
46162617843 (2026-11-28, on commit 23f7a86, whose `gen.js` is commit 7f9ddd6's); for each node the macOS and Ubuntu jobs gave the same ten digests. The test recomputes the digests under the running node and fails with
"the genre verdict for <id> is stale" when the digest recorded for that node major differs. If it fails after a deliberate change to a recipe or to `gen.js`, the remedy is a new
render review (`genres.md` section 6) and a new record, not editing the digest.

```json digests
{
 "by_node_major": {
  "20": {
   "didone": "a049b7bc098d5c5a84219de4dc0446bab0b01d595e77bb5d317c2748dd22b6a9",
   "fatface": "89e228b01ebd5c81a90c2415abcae399517416bb242cc4fe2e519e633965d9f9",
   "scotch": "a675ae354142ee9de59f32d8e20dc43989713caec4345c0ca024ebe155a28118",
   "clarendon": "601af23f74c3464e802b3e1e82f23bc8438698bc8269a6e43341fc3bcf815e70",
   "slab": "3f5d813c960f2d74b7dd9373a38d908afa76c66f2b762ea2fa45a3775b9879d0",
   "grot": "ef8293fc8c158343f373a02922c4cbf5a04c54223f3e8b0f7b31151baac7e459",
   "geometric": "94c169d32dc7264a3a74e45b2d1991d84a78d1cb5bfd54d3de4f5b9b8404befd",
   "reverse": "57149ccfb66784ecbc838d3edf8b2647d0954ffd87487e144809fcbd4762da68",
   "opsz-text": "7fea707bc9a47a932963d79f0debe621f96addb000b9dde54762b95e12f8b8c6",
   "opsz-display": "d34a3c0cd810843beff5014291e4e14d236765a42d284b8b2965a2be77b897c1"
  },
  "22": {
   "didone": "a049b7bc098d5c5a84219de4dc0446bab0b01d595e77bb5d317c2748dd22b6a9",
   "fatface": "89e228b01ebd5c81a90c2415abcae399517416bb242cc4fe2e519e633965d9f9",
   "scotch": "a675ae354142ee9de59f32d8e20dc43989713caec4345c0ca024ebe155a28118",
   "clarendon": "601af23f74c3464e802b3e1e82f23bc8438698bc8269a6e43341fc3bcf815e70",
   "slab": "3f5d813c960f2d74b7dd9373a38d908afa76c66f2b762ea2fa45a3775b9879d0",
   "grot": "ef8293fc8c158343f373a02922c4cbf5a04c54223f3e8b0f7b31151baac7e459",
   "geometric": "94c169d32dc7264a3a74e45b2d1991d84a78d1cb5bfd54d3de4f5b9b8404befd",
   "reverse": "57149ccfb66784ecbc838d3edf8b2647d0954ffd87487e144809fcbd4762da68",
   "opsz-text": "7fea707bc9a47a932963d79f0debe621f96addb000b9dde54762b95e12f8b8c6",
   "opsz-display": "d34a3c0cd810843beff5014291e4e14d236765a42d284b8b2965a2be77b897c1"
  },
  "26": {
   "didone": "a049b7bc098d5c5a84219de4dc0446bab0b01d595e77bb5d317c2748dd22b6a9",
   "fatface": "89e228b01ebd5c81a90c2415abcae399517416bb242cc4fe2e519e633965d9f9",
   "scotch": "a675ae354142ee9de59f32d8e20dc43989713caec4345c0ca024ebe155a28118",
   "clarendon": "601af23f74c3464e802b3e1e82f23bc8438698bc8269a6e43341fc3bcf815e70",
   "slab": "3f5d813c960f2d74b7dd9373a38d908afa76c66f2b762ea2fa45a3775b9879d0",
   "grot": "ef8293fc8c158343f373a02922c4cbf5a04c54223f3e8b0f7b31151baac7e459",
   "geometric": "94c169d32dc7264a3a74e45b2d1991d84a78d1cb5bfd54d3de4f5b9b8404befd",
   "reverse": "57149ccfb66784ecbc838d3edf8b2647d0954ffd87487e144809fcbd4762da68",
   "opsz-text": "7fea707bc9a47a932963d79f0debe621f96addb000b9dde54762b95e12f8b8c6",
   "opsz-display": "d34a3c0cd810843beff5014291e4e14d236765a42d284b8b2965a2be77b897c1"
  }
 }
}
```

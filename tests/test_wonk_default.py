"""An unset wonkAmount draws exactly what 0.11.0 drew (0.12.0).

WHAT IT'S FOR: `wonkAmount` replaces the fixed lean `x -= 0.045 * y` of the letters a concept names in `wonk`. A concept that does not
set it must keep the old drawing to the last coordinate, or every face built with a `wonk` concept changes under a release that
says its output is unchanged. This test draws every glyph of every shipped concept with every key leaning, and compares the drawing
with the one the previous release's generator makes, polygon for polygon.

How the measure works. The previous release is `git show 4efcca7:scripts/gen.js`, the last commit that changed scripts/gen.js
before 0.12.0 (`git log -1 --format=%h -- scripts/gen.js`, 2026-11-25), written to a temporary folder. tests/wonk_amount_probe.js
(mode `old`) loads both generators afresh for each concept and style and reports, per glyph draw, whether polys, adv, L, R, sig and
runs are exactly equal, and whether the old drawing leans at all (differs from the old drawing of the same concept with wonk empty).
The concepts with a `cut` end are left out (found per file with tests/cut_end_probe.js `cutconcepts`, and asserted to be exactly
`field` of bract and `windswept` of driftwood, so a new `cut` concept is noticed): 0.13.0 redraws their `cut` ends, so their drawing
differs from 0.11.0's for a reason that is not the lean, and nothing here compares their lean with 0.11.0's.
The floors keep the test from passing on nothing: it compares at least 6500 draws, and at least 6500 of them are of letters that lean.
The amount 0.045 is restated nowhere in this file; the old generator is the reference. Since 0.14.0 it is given the shipped edge reader
(tests/old_generator.py), so the comparison holds what changed apart from the way the spacing profile is read.

FONT_DESIGN_WONK_SCRIPTS names another copy of the whole scripts/ folder (see tests/test_wonk_amount.py); unset, the real one.
"""
import importlib.util as _ilu
import json
import os
import pathlib
import pathlib as _pl
import subprocess

from old_generator import read_edges

# Load tests/conftest.py by path: a combined run with scripts/tests/ puts that folder's conftest in sys.modules as
# "conftest", so a plain `from conftest import ...` would get the wrong module.
_spec = _ilu.spec_from_file_location("repo_tests_conftest", _pl.Path(__file__).resolve().parent / "conftest.py")
_mod = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

REPO = _mod.REPO
node = _mod.node
run = _mod.run

SCRIPTS = pathlib.Path(os.environ.get("FONT_DESIGN_WONK_SCRIPTS", REPO / "scripts"))
GEN = SCRIPTS / "gen.js"
PROBE = REPO / "tests" / "wonk_amount_probe.js"
CUT_PROBE = REPO / "tests" / "cut_end_probe.js"
GEN_0_11_0 = "4efcca7"  # the last commit that changed scripts/gen.js before 0.12.0
CONCEPT_FILES = [REPO / "examples" / e / "concepts.js" for e in ("neutral", "bract", "driftwood")]
DRAWS_FLOOR = 6500  # measured 6812 draws without the two cut concepts on 2026-11-25
LEANING_FLOOR = 6500  # measured 6781 of them leaning on 2026-11-25
CUT_CONCEPTS = {("bract", "field"), ("driftwood", "windswept")}  # the concepts with a `cut` end, left out


def test_an_unset_wonkamount_draws_what_0_11_0_drew(tmp_path):
    """Across the whole generator against the previous release: with every key named in wonk and no wonkAmount, every glyph of every
    shipped concept, roman and italic, at mult 1 and 1.65, is drawn exactly as the 0.11.0 generator draws it."""
    r = subprocess.run(["git", "show", f"{GEN_0_11_0}:scripts/gen.js"], cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0, f"git show {GEN_0_11_0}:scripts/gen.js exited {r.returncode} (this test needs a git checkout with that commit):\n{r.stderr[-1000:]}"
    old = tmp_path / "old" / "gen.js"
    old.parent.mkdir()
    old.write_text(r.stdout, encoding="utf-8")
    read_edges(old, GEN)  # 0.11.0 given the shipped edge reader (tests/old_generator.py): only what changed apart from the reader is compared
    draws = []
    found = set()
    for f in CONCEPT_FILES:
        q = run([node(), str(CUT_PROBE), "cutconcepts", str(SCRIPTS), json.dumps({"files": [str(f)]})])
        assert q.returncode == 0, f"cut_end_probe.js cutconcepts exited {q.returncode} on {f}:\n{q.stderr[-2000:]}"
        cut = {r["concept"] for r in json.loads(q.stdout)}
        found |= {(f.parent.name, c) for c in cut}
        spec = {"file": str(f), "styles": ["roman", "italic"], "mults": [1, 1.65], "old": str(old)}
        p = run([node(), str(PROBE), str(GEN), "old", json.dumps(spec)])
        assert p.returncode == 0, f"wonk_amount_probe.js old exited {p.returncode} on {f}:\n{p.stderr[-2000:]}"
        draws += [d for d in json.loads(p.stdout) if d["concept"] not in cut]
    assert found == CUT_CONCEPTS, (f"the concepts with a cut end are {sorted(found)}, expected {sorted(CUT_CONCEPTS)}; "
                                   "a new one is left out of this comparison only after it is named here")
    assert len(draws) >= DRAWS_FLOOR, f"only {len(draws)} glyph draws were compared, expected at least {DRAWS_FLOOR}"
    leaning = [d for d in draws if d["leaning"]]
    assert len(leaning) >= LEANING_FLOOR, f"only {len(leaning)} of {len(draws)} compared draws are of a letter that leans, expected at least {LEANING_FLOOR}"
    differ = [d for d in draws if not d["same"]]
    assert not differ, (f"WONK-DEFAULT: {len(differ)} of {len(draws)} glyph draws differ from the {GEN_0_11_0} generator; first ten "
                        f"(concept, style, mult, key): {[(d['concept'], d['style'], d['mult'], d['key']) for d in differ[:10]]}")

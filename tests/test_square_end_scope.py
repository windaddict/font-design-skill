"""Every outline is still the 0.13.0 outline, moved along x and nothing else (0.14.0, issue #33).

WHAT IT'S FOR: 0.14.0 reads the spacing profile from the outline's edges, which moves sidebearings, advances and automatic kerns on
every face by design. The change must not touch what a glyph looks like. This test is the proof that nothing else moved: for the
four examples, every master, every key the generator draws, tests/outline_shift_probe.js draws the glyph with the generator under
test and with the 0.13.0 generator, read from git (`GEN_0_13_0`, the last commit that changed scripts/gen.js before this release),
and holds them to the same number of polygons and points, the same `runs`, `sig`, `minw` and `minwStroke`, and every point equal
to the old one moved by one x amount per glyph (the shift of its first point), to 1e-6 units.

It pins behaviour that already holds, so it passes when written: on the commit before the fix the two generators are the same
file. It says nothing about advances, profiles or kerns. The probe counts what it compared, and the test holds the count (every
master of every group, 131 glyphs or more each), so an empty run cannot pass. The marker is SCOPE-0-13-0.

Proof by mutation (one edit of scripts/gen.js, restored afterwards): in glyph(), the `polys:` line adds `(q[1] > 400 ? 0.001 : 0)`
to every x, which shears each glyph that has points on both sides of y 400 by a thousandth of a unit. That is a change of shape and
not a shift, and this test must go red at SCOPE-0-13-0.

FONT_DESIGN_SQUARE_SCRIPTS names another copy of the whole scripts/ folder to test; unset, the real one. The 0.13.0 generator is
read with `git show`, so the test needs a git checkout.
"""
import concurrent.futures
import importlib.util as _ilu
import json
import os
import pathlib
import pathlib as _pl
import subprocess

_spec = _ilu.spec_from_file_location("repo_tests_conftest", _pl.Path(__file__).resolve().parent / "conftest.py")
_mod = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

REPO = _mod.REPO
node = _mod.node
run = _mod.run

GEN_0_13_0 = "b6a1afe"  # the last commit that changed scripts/gen.js before this one: `git show b6a1afe:scripts/gen.js`
SCRIPTS = pathlib.Path(os.environ.get("FONT_DESIGN_SQUARE_SCRIPTS", REPO / "scripts"))
PROBE = REPO / "tests" / "outline_shift_probe.js"
EXAMPLES = ("neutral", "bract", "driftwood", "tiki-terminal")


def probe(gen_old, example):
    r = run([node(), str(PROBE), str(SCRIPTS / "gen.js"), str(gen_old), str(REPO / "examples" / example / "font.json")])
    assert r.returncode == 0, f"outline_shift_probe.js {example} exited {r.returncode}:\n{r.stderr[-2000:]}"
    return json.loads(r.stdout)


def test_only_positions_moved_since_0_13_0(tmp_path):
    """Every glyph of every master of the four examples: same drawn set, polygon and point counts, runs, sig, minw and minwStroke as
    0.13.0, and every point the old one moved by one x shift per glyph (1e-6). Before that assertion: every master of every group
    was drawn and 131 glyphs or more per master were compared. SCOPE-0-13-0 is the marker; its message counts the differences by
    kind and names the first of each."""
    git = subprocess.run(["git", "-C", str(REPO), "show", f"{GEN_0_13_0}:scripts/gen.js"], capture_output=True)
    assert git.returncode == 0, f"git show {GEN_0_13_0}:scripts/gen.js failed: {git.stderr.decode()[:300]}"
    old = tmp_path / "gen-0.13.0.js"
    old.write_bytes(git.stdout)
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(EXAMPLES)) as pool:
        results = dict(zip(EXAMPLES, pool.map(lambda e: probe(old, e), EXAMPLES)))
    differ = []
    for example, res in results.items():
        font = json.loads((REPO / "examples" / example / "font.json").read_text())
        want = [f"{g}/{m}" for g, grp in font["groups"].items() for m in grp["masters"]]
        assert res["masters"] == want, f"{example}: the probe drew {res['masters']}, font.json declares {want}"
        glyphs = res["checked"]["glyphs"]
        assert glyphs >= 131 * len(want), f"{example}: only {glyphs} glyphs compared over {len(want)} masters, {131 * len(want)} or more expected"
        differ += [dict(d, example=example) for d in res["differ"]]
    kinds = {}
    for d in differ:
        kinds.setdefault(d["what"], []).append(d)
    summary = {w: f"{len(v)} glyphs, first {json.dumps(v[0], ensure_ascii=False)}" for w, v in kinds.items()}
    assert not differ, f"SCOPE-0-13-0: an outline changed in more than its x position since 0.13.0: {json.dumps(summary, ensure_ascii=False)}"

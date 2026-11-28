"""The spacing profile reads every edge of a glyph, so a square stroke end cannot be missed (issue #33).

WHAT IT'S FOR: scripts/gen.js `glyph()` measures each glyph into 54 bins of 20 units, and the profile sets the sidebearings and
the automatic kern. A cap that closes a stroke end is one segment with two points, so a bin it crosses without a point in it read
whatever lay behind the end, and the kern pulled the two letters together until their outlines touched (Tiki Terminal, 424 pairs).
These four tests hold the profile to the outline at four levels, lowest first:
  1. one function through its public entry (`glyph()`), on a skeleton made for the case: a bin between the corners of a square end;
  2. across functions: `glyph()`'s profile against `glyph()`'s own polygons, read edge by edge by tests/edge_profile.py;
  3. the data flow from `glyph()` into `kern()`: no kerned pair of outlines is closer than the kern's clearance in any bin;
  4. the whole tool: Tiki Terminal built without its zero hand pairs, shaped by HarfBuzz, measured as contour distance.
Each has one decisive assert whose message starts with a marker (SQUARE-END-BIN:, PROFILE-EDGES:, KERN-CLEARANCE:, TIKI-SQUARE-ENDS:).

What these tests do not hold. Test 4 sees contour distance at the five locations of tests/pair_gap.py: not containment, and no
location between them. Tests 2 and 3 leave out every glyph that reads a `prof` body (a substitute for the drawn polygon that the
profile reads since 0.9.0 and 0.10.0), because for those the profile is not the drawn outline's by design. For the neutral, Bract
and Driftwood examples nothing here shows that a pair involving such a glyph keeps the clearance: the fix guarantees the clearance
for the polygons the profile measures, and says nothing more. The `prof` set is joint_changes.OUTLINES[(example, group)] for those
three, and `2 4 5 7 Z z e E` with the four accented e for Tiki Terminal. Test 3 holds a horizontal gap per bin, which is what the
generator promises, not a contour distance.

FONT_DESIGN_SQUARE_SCRIPTS names another copy of the whole scripts/ folder to test (gen.js, export.js, build.py); unset, the real one.
"""
import concurrent.futures
import importlib.util as _ilu
import json
import os
import pathlib
import pathlib as _pl
import shutil
import subprocess
import sys
import tempfile

# Load tests/conftest.py and tests/pair_gap.py by path: a combined run with scripts/tests/ puts that folder's conftest in sys.modules.
_HERE = _pl.Path(__file__).resolve().parent


def _load(name, file):
    spec = _ilu.spec_from_file_location(name, _HERE / file)
    mod = _ilu.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_conf = _load("repo_tests_conftest", "conftest.py")
pair_gap = _load("repo_tests_pair_gap", "pair_gap.py")
edge_profile = _load("repo_tests_edge_profile", "edge_profile.py").edge_profile

REPO = _conf.REPO
node = _conf.node
run = _conf.run

from joint_changes import OUTLINES  # noqa: E402

SCRIPTS = pathlib.Path(os.environ.get("FONT_DESIGN_SQUARE_SCRIPTS", REPO / "scripts"))
PROBE = REPO / "tests" / "square_end_probe.js"
EXAMPLES = ("neutral", "bract", "driftwood", "tiki-terminal")
BIN, BMIN, NB = 20, -260, 54
TIKI_PROF = frozenset("2457Zz") | frozenset("eEèéêë")
TOL = 1e-6


def prof_set(example, group):
    """The glyphs whose spacing profile reads a `prof` body, so the drawn polygon is not what the profile measures."""
    if example == "tiki-terminal":
        return TIKI_PROF
    return OUTLINES[(example, group)]


def _probe(*args):
    r = run([node(), str(PROBE), *map(str, args)])
    assert r.returncode == 0, f"square_end_probe.js {' '.join(map(str, args[:1]))} exited {r.returncode}:\n{r.stderr[-2000:]}"
    return json.loads(r.stdout)


def _masters(example):
    return _probe("masters", SCRIPTS / "gen.js", REPO / "examples" / example / "font.json")["masters"]


def _all_masters():
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(EXAMPLES)) as pool:
        return dict(zip(EXAMPLES, pool.map(_masters, EXAMPLES)))


def _declared(example):
    font = json.loads((REPO / "examples" / example / "font.json").read_text())
    return [f"{g}/{m}" for g, grp in font["groups"].items() for m in grp["masters"]]


def test_a_bin_between_the_corners_of_a_square_end_reads_the_end():
    """The synthetic glyph (a stem and a level bar with a square end, drawn with the neutral example's first concept at mult 1 and
    1.5): every bin in which the bar's end segment (the two points of polygon 1 at the glyph's greatest x) has length reads that x
    in `R`, to 1e-6. Before that assertion: the key was free, two polygons were drawn, and at least three bins lie strictly between
    the two corner bins, so the case is on the page. On main the bins between the corners read the stem or the bar's body (361.02,
    165.66 at mult 1 where the end stands at 410.55)."""
    res = _probe("synthetic", SCRIPTS / "gen.js", REPO / "examples" / "neutral" / "concepts.js")
    assert [d["mult"] for d in res["draws"]] == [1, 1.5], f"the probe drew {[d['mult'] for d in res['draws']]}, not mult 1 and 1.5"
    wrong = []
    for d in res["draws"]:
        assert len(d["polys"]) == 2, f"mult {d['mult']}: the synthetic glyph has {len(d['polys'])} polygons, not 2 (a stem and a bar)"
        bar = d["polys"][1]
        xmax = max(q[0] for q in bar)
        end = sorted(q[1] for q in bar if q[0] == xmax)
        assert len(end) == 2, f"mult {d['mult']}: the bar has {len(end)} points at its greatest x, not the 2 of a square end"
        lo_b, hi_b = (int((y - BMIN) // BIN) for y in end)
        between = [b for b in range(lo_b + 1, hi_b)]
        assert len(between) >= 3, f"mult {d['mult']}: only {len(between)} bins lie between the corner bins of the end; the case is not on the page"
        for b in range(lo_b, hi_b + 1):
            band_lo, band_hi = BMIN + b * BIN, BMIN + (b + 1) * BIN
            if min(end[1], band_hi) - max(end[0], band_lo) > 0:
                got = d["R"][b]
                if got is None or abs(got - xmax) > TOL:
                    wrong.append((d["mult"], b, got, round(xmax, 4)))
    assert not wrong, f"SQUARE-END-BIN: a bin the bar's end crosses does not read the end; (mult, bin, R, end x): {wrong}"


def test_the_profile_is_the_outline_read_edge_by_edge():
    """Every example, every master, every glyph outside the `prof` set: L and R equal edge_profile(polys) in all 54 bins to 1e-6,
    with the same Nones. Before that assertion: the masters drawn are the ones font.json declares, and at least 110 glyphs per
    master were compared. On main Tiki Terminal's Reg has 9,073 bins on 133 glyphs that differ."""
    results = _all_masters()
    bad, seen = {}, {}
    for example, masters in results.items():
        assert [f"{m['group']}/{m['master']}" for m in masters] == _declared(example), f"{example}: the probe drew other masters than font.json declares"
        for m in masters:
            skip = prof_set(example, m["group"])
            compared = 0
            for key, g in m["glyphs"].items():
                if key in skip:
                    continue
                compared += 1
                L, R = edge_profile(g["polys"])
                for side, want, got in (("L", L, g["L"]), ("R", R, g["R"])):
                    for b in range(NB):
                        if (want[b] is None) != (got[b] is None) or (want[b] is not None and abs(want[b] - got[b]) > TOL):
                            bad.setdefault(f"{example}/{m['group']}/{m['master']}", []).append((key, side, b))
            seen[f"{example}/{m['group']}/{m['master']}"] = compared
            assert compared >= 110, f"{example}/{m['group']}/{m['master']}: only {compared} glyphs compared, 110 or more expected"
    summary = {k: f"{len(v)} bins on {len({x[0] for x in v})} glyphs, first {v[:3]}" for k, v in bad.items()}
    assert not bad, f"PROFILE-EDGES: the spacing profile is not the outline's edges: {json.dumps(summary, ensure_ascii=False)}"


def test_no_automatic_kern_brings_two_outlines_under_the_clearance():
    """Every example, every master, every ordered pair of glyphs outside the `prof` set: with the generator's own kern added, the
    smallest horizontal gap between the two outlines over the bins both have ink in (profiles from edge_profile) is at least
    14 + 0.05 W - 1e-6, or the kern is at its cap of 80. Before that assertion: at least 10,000 pairs per master were compared.
    On main 1,948 to 3,604 pairs per Tiki Terminal master fail, the worst by 129 units."""
    results = _all_masters()
    bad, worst = {}, {}
    for example, masters in results.items():
        for m in masters:
            skip = prof_set(example, m["group"])
            keys = [k for k in m["keys"] if k not in skip]
            idx = {k: m["keys"].index(k) for k in keys}
            prof = {k: edge_profile(m["glyphs"][k]["polys"]) for k in keys}
            need = 14 + 0.05 * m["W"] - TOL
            tag = f"{example}/{m['group']}/{m['master']}"
            pairs = 0
            for a in keys:
                ra, adva = prof[a][1], m["glyphs"][a]["adv"]
                for b in keys:
                    pairs += 1
                    k = m["kern"][idx[a]][idx[b]]
                    if k >= 80 - 1e-9:
                        continue
                    lb = prof[b][0]
                    gap = min(((adva - ra[i]) + lb[i] + k for i in range(NB) if ra[i] is not None and lb[i] is not None), default=None)
                    if gap is not None and gap < need:
                        bad.setdefault(tag, []).append((a, b))
                        worst[tag] = min(worst.get(tag, gap), gap)
            assert pairs >= 10000, f"{tag}: only {pairs} pairs compared, 10,000 or more expected"
    summary = {k: f"{len(v)} pairs, smallest gap {worst[k]:.1f}, first {v[:3]}" for k, v in bad.items()}
    assert not bad, f"KERN-CLEARANCE: kerned outlines come under the clearance in some bin: {json.dumps(summary, ensure_ascii=False)}"


def _build_without_zero_pairs():
    """Tiki Terminal copied (without out/) to a temporary folder with every zero hand pair removed, and built there with the scripts
    under test. Returns (woff2 path, font.json dict)."""
    face = REPO / "examples" / "tiki-terminal"
    dest = pathlib.Path(tempfile.mkdtemp(prefix="square-end-tiki-")) / "tiki-terminal"
    shutil.copytree(face, dest, ignore=shutil.ignore_patterns("out"))
    cfg = json.loads((dest / "font.json").read_text(encoding="utf-8"))
    cfg["kerning"]["hand"] = {k: v for k, v in cfg["kerning"]["hand"].items() if v != 0}
    (dest / "font.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    done = subprocess.run([sys.executable, str(SCRIPTS / "build.py"), "--font", str(dest / "font.json")], capture_output=True, text=True, cwd=REPO, timeout=900)
    assert done.returncode == 0, f"build.py failed on the copy:\n{(done.stderr or done.stdout)[-2000:]}"
    manifest = json.loads((dest / "out" / "manifest.json").read_text(encoding="utf-8"))
    return dest / manifest["groups"]["roman"]["file"], cfg


def test_square_ended_pairs_do_not_touch_without_the_zero_list():
    """Tiki Terminal built with every zero hand pair removed, scanned at limit 12 at the five locations of tests/pair_gap.py, kern-set
    pairs only. One assert, observed against expected: each location measured at least 18,000 pairs; no pair touches or crosses at
    the four master locations; at the middle location none touches except `:` before `4` and `;` before `4` (the kern is interpolated
    and the profile is not); the pairs T|Y, Z|z, E|S, L|7 and r|t are not under 12 anywhere; and at most 60 pairs are under 12 over
    the five locations. On main 424 pairs touch."""
    woff2, cfg = _build_without_zero_pairs()
    kern_set = cfg["kerning"]["set"]
    masters_locs = [n for n in pair_gap.LOCATIONS if n != "middle"]
    measured, close = {}, {}
    for name, loc in pair_gap.LOCATIONS.items():
        r = pair_gap.scan(woff2, loc, 12)
        measured[name] = r["measured"]
        close[name] = pair_gap.kern_set_filter(r["close"], kern_set)
    union = {}
    for d in close.values():
        for k, v in d.items():
            union[k] = min(v, union.get(k, v))
    named = ["T|Y", "Z|z", "E|S", "L|7", "r|t"]
    observed = {
        "locations_measuring_under_18000": sorted(n for n, c in measured.items() if c < 18000),
        "touching_at_a_master": {n: sorted(k for k, v in close[n].items() if v <= 0) for n in masters_locs},
        "touching_at_middle_beyond_colon_semicolon_4": sorted(k for k, v in close["middle"].items() if v <= 0 and k not in (":|4", ";|4")),
        "named_pairs_under_12": sorted(k for k in named if k in union),
        "pairs_under_12_at_most_60": len(union) <= 60,
    }
    expected = {
        "locations_measuring_under_18000": [],
        "touching_at_a_master": {n: [] for n in masters_locs},
        "touching_at_middle_beyond_colon_semicolon_4": [],
        "named_pairs_under_12": [],
        "pairs_under_12_at_most_60": True,
    }
    summary = {k: (v if not isinstance(v, (list, dict)) else (len(v) if isinstance(v, list) else {n: len(x) for n, x in v.items()})) for k, v in observed.items()}
    rest = {k: v for k, v in observed.items() if k != "touching_at_a_master"}
    detail = json.dumps(rest, ensure_ascii=False)[:600]
    assert observed == expected, f"TIKI-SQUARE-ENDS: square-ended pairs touch without the zero list; counts {summary}, union under 12: {len(union)}, observed {detail}"  # noqa: E501

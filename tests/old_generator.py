"""Gives an older gen.js the spacing profile reader this tree ships (tests that compare this tree with an earlier release).

WHAT IT'S FOR: six tests hold that "nothing but X changed since release R" by drawing with R's generator, read from git, and with
this tree's, and comparing advances, profiles and kerns. Since 0.14.0 the profile reads polygon edges (`binProfile` in
scripts/gen.js) and every older release read polygon points, so every advance, profile and kern differs from every older release
and those comparisons could no longer see what they were written to see. `read_edges` rewrites the older file so that its point
loop calls the shipped `binProfile`; the comparison then holds everything except the way the profile is read.

Exact claim: after `read_edges`, the old and the new generator differ in everything the release changed apart from the profile
reader. A defect inside `binProfile` is on both sides, so these tests cannot see it; tests/test_square_end_spacing.py holds the reader.
"""
import pathlib
import re
import subprocess

REPO = pathlib.Path(__file__).resolve().parent.parent

# the five-line point loop every release from 0.4.0 to 0.13.0 has, over `polys` (0.4.0, 0.5.0) or `profs` (0.9.0 on)
LOOP = re.compile(
    r"  var minX = Infinity, maxX = -Infinity, Lb = new Array\(NB\)\.fill\(Infinity\), Rb = new Array\(NB\)\.fill\(-Infinity\);\n"
    r"  (polys|profs)\.forEach\(function \(p\) \{ p\.forEach\(function \(q\) \{\n"
    r"    if \(q\[0\] < minX\) minX = q\[0\]; if \(q\[0\] > maxX\) maxX = q\[0\];\n"
    r"    var b = binOf\(q\[1\]\); if \(b >= 0 && b < NB\) \{ if \(q\[0\] < Lb\[b\]\) Lb\[b\] = q\[0\]; if \(q\[0\] > Rb\[b\]\) Rb\[b\] = q\[0\]; \}\n"
    r"  \}\); \}\);\n"
)


def shipped_binprofile(gen=None):
    """The source text of `binProfile` in the generator under test (scripts/gen.js unless `gen` names another), got by running it."""
    gen = pathlib.Path(gen) if gen else REPO / "scripts" / "gen.js"
    r = subprocess.run(["node", "-e", 'process.stdout.write(require(process.argv[1]).binProfile.toString())', str(gen.resolve())],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"could not read binProfile from {gen}: {r.stderr[-500:]}"
    assert r.stdout.startswith("function binProfile("), f"binProfile from {gen} does not start as a function: {r.stdout[:80]!r}"
    return r.stdout


def read_edges(path, gen=None):
    """Rewrites the older generator at `path` in place so its spacing profile is read by the shipped `binProfile`. Asserts that the
    point loop was found exactly once. Returns `path`."""
    path = pathlib.Path(path)
    text = path.read_text(encoding="utf-8")
    found = list(LOOP.finditer(text))
    assert len(found) == 1, f"{path}: expected the point loop of the spacing profile once, found {len(found)}"
    assert text.count("var cache = {};\n") == 1, f"{path}: expected one `var cache = {{}};` to place binProfile above"
    name = found[0].group(1)
    call = f"  var pr = binProfile({name}), minX = pr.minX, maxX = pr.maxX, Lb = pr.L, Rb = pr.R;\n"
    text = text[:found[0].start()] + call + text[found[0].end():]
    text = text.replace("var cache = {};\n", shipped_binprofile(gen) + "\nvar cache = {};\n", 1)
    path.write_text(text, encoding="utf-8")
    return path

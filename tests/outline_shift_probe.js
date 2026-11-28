// tests/outline_shift_probe.js: compares every glyph two generators draw, for tests/test_square_end_scope.py.
//
// WHAT IT'S FOR: 0.14.0 changes how the spacing profile is read, so sidebearings, advances and kerns move on every face. The
// promise that nothing else moved is that every outline is the 0.13.0 outline shifted along x by one amount per glyph. This script
// measures that at full precision: it draws the same masters with the generator under test and with the 0.13.0 generator and reports
// every glyph whose drawing differs in anything but that shift.
//
//   node tests/outline_shift_probe.js GEN_UNDER_TEST GEN_0_13_0 FONT_JSON
//
// For every master of every group of FONT_JSON, for every key of G: both generators must agree on whether the glyph is drawn, on the
// number of polygons and of points in each, and on `runs`, `sig`, `minw` and `minwStroke`; and every point of the new glyph must be
// the old point with one x shift per glyph (the shift of its first point) and the same y, to 1e-6. Prints
//   {masters: [...], checked: {glyphs}, differ: [{group, master, key, what, ...}]}
// `checked` counts the glyphs compared, so a test can tell a clean run from an empty one. It says nothing about advances,
// profiles or kerns, which move by design. The export.js beside GEN_UNDER_TEST reads font.json, so that folder must be a whole copy
// of scripts/.
// Copyright 2026 John Knox. MIT licence.
"use strict";
const path = require("path");

if (process.argv.length < 5) { console.error("usage: node tests/outline_shift_probe.js GEN_UNDER_TEST GEN_0_13_0 FONT_JSON"); process.exit(2); }
const genNew = path.resolve(process.argv[2]), genOld = path.resolve(process.argv[3]), fontPath = path.resolve(process.argv[4]);
if (genNew === genOld) { console.error("outline_shift_probe.js: both generators are the same file; the comparison would read one module twice"); process.exit(2); }
const TOL = 1e-6;

function main() {
  const mNew = require(genNew), mOld = require(genOld);
  const cfg = require(path.join(path.dirname(genNew), "export.js")).loadFontConfig(fontPath);
  const cNew = mNew.loadConcepts(cfg._conceptsPath), cOld = mOld.loadConcepts(cfg._conceptsPath);
  if (cfg._skeletonsPath) { mNew.applySkeletons(require(cfg._skeletonsPath), cfg.skeletons); mOld.applySkeletons(require(cfg._skeletonsPath), cfg.skeletons); }
  const keys = Object.keys(mNew.G);
  if (JSON.stringify(keys) !== JSON.stringify(Object.keys(mOld.G))) throw new Error("the two generators draw different sets of keys");
  const out = { masters: [], checked: { glyphs: 0 }, differ: [] };
  for (const gname of Object.keys(cfg.groups)) {
    const group = cfg.groups[gname], italic = group.italic ? (group.italic_angle || 10) : false;
    for (const mname of Object.keys(group.masters)) {
      const spec = group.masters[mname];
      const PN = mNew.params(mNew.conceptById(cNew, spec.concept), spec.mult, italic), PO = mOld.params(mOld.conceptById(cOld, spec.concept), spec.mult, italic);
      const meta = { group: gname, master: mname };
      out.masters.push(gname + "/" + mname);
      const note = (key, what, extra) => out.differ.push(Object.assign({ key, what }, meta, extra || {}));
      for (const k of keys) {
        const n = mNew.glyph(k, PN), o = mOld.glyph(k, PO);
        if (!n !== !o) { note(k, "presence", { old: !!o, new: !!n }); continue; }
        if (!n) continue;
        out.checked.glyphs++;
        if (n.polys.length !== o.polys.length) { note(k, "polygon count", { old: o.polys.length, new: n.polys.length }); continue; }
        const counts = (g) => g.polys.map((p) => p.length);
        if (JSON.stringify(counts(n)) !== JSON.stringify(counts(o))) { note(k, "point count", { old: counts(o), new: counts(n) }); continue; }
        for (const f of ["runs", "sig", "minw", "minwStroke"]) {
          if (JSON.stringify(n[f]) !== JSON.stringify(o[f])) note(k, f);
        }
        const dx = n.polys[0] && n.polys[0].length ? n.polys[0][0][0] - o.polys[0][0][0] : 0;
        let worst = 0, where = null;
        n.polys.forEach((p, i) => p.forEach((q, j) => {
          const dev = Math.max(Math.abs(q[0] - o.polys[i][j][0] - dx), Math.abs(q[1] - o.polys[i][j][1]));
          if (!(dev <= worst)) { worst = dev; where = [i, j]; }
        }));
        if (!(worst <= TOL)) note(k, "shape", { deviation: worst, at: where });
      }
    }
  }
  process.stdout.write(JSON.stringify(out));
}

try { main(); } catch (e) { console.error("outline_shift_probe.js: " + (e && e.stack || e)); process.exitCode = 1; }

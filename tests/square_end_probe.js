// tests/square_end_probe.js: draws glyphs with the generator under test and prints what the spacing tests compare, for
// tests/test_square_end_spacing.py.
//
// WHAT IT'S FOR: the spacing profile (`L`, `R`, 54 bins of 20 units from y -260) sets every sidebearing and automatic kern, and
// issue #33 is a profile that misses a square stroke end. The tests need the generator's own numbers, unrounded, next to the polygons
// they came from, so a second reading of the polygons (tests/edge_profile.py) can be held against them. export.js rounds, so it
// cannot be the source.
//
//   node tests/square_end_probe.js synthetic GEN CONCEPTS
//   node tests/square_end_probe.js masters   GEN FONT_JSON
//
// synthetic: adds one key, "¤", to the live table G: a stem and a level bar with a square end (S("M 100 330 L 420 330", "j", "j")).
//   Exits non-zero when the generator already draws that key. Draws it with the first concept of CONCEPTS at mult 1 and 1.5 and
//   prints {draws: [{mult, adv, polys, L, R}]}.
// masters: for every master of every group of FONT_JSON (the export.js beside GEN reads it, with the face's skeletons applied), for
//   every key the generator draws: adv, polys, L, R; and the automatic kern of every ordered pair of those keys with the face's
//   own kerning.sparse_cap. Prints {masters: [{group, master, italic, W, keys, glyphs: {key: {adv, polys, L, R}}, kern: [[..]]}]}
//   where kern[i][j] is the kern of keys[i] before keys[j]. A value that is not finite ends the probe with a non-zero exit.
// Copyright 2026 John Knox. MIT licence.
"use strict";
const path = require("path");

const KEY = "¤";
function finite(v, where) { if (!Number.isFinite(v)) throw new Error(where + " is not finite: " + String(v)); return v; }

function synthetic(genPath, conceptsPath) {
  const gen = require(genPath);
  if (KEY in gen.G) throw new Error("the generator already draws " + JSON.stringify(KEY) + "; the synthetic glyph needs a free key");
  gen.G[KEY] = [gen.S("M 100 700 L 100 0", "j", "j"), gen.S("M 100 330 L 420 330", "j", "j")];
  const concept = gen.loadConcepts(conceptsPath)[0];
  const draws = [];
  for (const mult of [1, 1.5]) {
    const P = gen.params(concept, mult, false);
    const g = gen.glyph(KEY, P);
    if (!g) throw new Error("the generator did not draw " + JSON.stringify(KEY));
    draws.push({ mult, adv: finite(g.adv, "adv"), polys: g.polys, L: g.L, R: g.R });
  }
  process.stdout.write(JSON.stringify({ draws }));
}

function masters(genPath, fontPath) {
  const gen = require(genPath);
  const cfg = require(path.join(path.dirname(genPath), "export.js")).loadFontConfig(fontPath);
  const concepts = gen.loadConcepts(cfg._conceptsPath);
  if (cfg._skeletonsPath) gen.applySkeletons(require(cfg._skeletonsPath), cfg.skeletons);
  const keys = Object.keys(gen.G), sparse = cfg.kerning.sparse_cap, out = { masters: [] };
  for (const gname of Object.keys(cfg.groups)) {
    const group = cfg.groups[gname], italic = group.italic ? (group.italic_angle || 10) : false;
    for (const mname of Object.keys(group.masters)) {
      const spec = group.masters[mname];
      const P = gen.params(gen.conceptById(concepts, spec.concept), spec.mult, italic);
      const glyphs = {}, live = [];
      for (const k of keys) {
        const g = gen.glyph(k, P);
        if (!g) continue;
        const where = gname + "/" + mname + " glyph " + JSON.stringify(k);
        finite(g.adv, where + " advance");
        for (const side of ["L", "R"]) g[side].forEach((v, i) => { if (v !== null) finite(v, where + " profile " + side + " bin " + i); });
        g.polys.forEach((p) => p.forEach((q) => { finite(q[0], where + " x"); finite(q[1], where + " y"); }));
        glyphs[k] = { adv: g.adv, polys: g.polys, L: g.L, R: g.R };
        live.push(k);
      }
      const kern = live.map((a) => live.map((b) => finite(gen.kern(gen.glyph(a, P), gen.glyph(b, P), P, sparse), gname + "/" + mname + " kern " + JSON.stringify(a) + "|" + JSON.stringify(b))));
      out.masters.push({ group: gname, master: mname, italic: !!italic, W: P.W, keys: live, glyphs, kern });
    }
  }
  process.stdout.write(JSON.stringify(out));
}

if (process.argv.length < 5) { console.error("usage: node tests/square_end_probe.js synthetic GEN CONCEPTS | masters GEN FONT_JSON"); process.exit(2); }
try {
  const mode = process.argv[2], gen = path.resolve(process.argv[3]), arg = path.resolve(process.argv[4]);
  if (mode === "synthetic") synthetic(gen, arg);
  else if (mode === "masters") masters(gen, arg);
  else { console.error("square_end_probe.js: unknown mode " + mode); process.exit(2); }
} catch (e) { console.error("square_end_probe.js: " + (e && e.stack || e)); process.exitCode = 1; }

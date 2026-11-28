"""An independent reading of the spacing profile, taken from the outline's edges (tests/test_square_end_spacing.py).

WHAT IT'S FOR: the generator measures each glyph into 54 bins of 20 units (from y = -260) and sets sidebearings and automatic kerns
from them. A test that holds that profile to the polygons the generator returns needs a second reading of the same polygons that
shares no code with scripts/gen.js. `edge_profile` is that reading, written from the definition below, not from the generator.

Exact guarantee: L[b] and R[b] are the least and greatest x of the outline of the polygons given, inside bin b's band (y from
-260 + 20 b up to -260 + 20 (b + 1)). Every edge is clipped to each band it has length in, and x is taken at the two ends of the
clipped part, which are its extremes there because an edge is straight. Every point also counts in floor((y + 260) / 20), so a
point on a band boundary belongs to the band above. A bin no edge or point reaches is None.

Its limit: it reads the polygons it is given, normally `g.polys`, the DRAWN outline. The generator reads a substitute body (`prof`)
for some glyphs, so on those glyphs the two differ by design; the tests name them and leave them out (docs, plan section 0.3).
"""
import math

BIN = 20
BMIN = -260
NB = 54


def edge_profile(polys):
    """Returns (L, R): two lists of NB values, each a float or None. `polys` is a list of closed polygons, each a list of [x, y]."""
    lo_x = [math.inf] * NB
    hi_x = [-math.inf] * NB

    def put(b, x):
        if 0 <= b < NB:
            if x < lo_x[b]:
                lo_x[b] = x
            if x > hi_x[b]:
                hi_x[b] = x

    for poly in polys:
        n = len(poly)
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
            put(math.floor((y0 - BMIN) / BIN), x0)
            if y0 == y1:
                continue
            if y0 > y1:
                x0, y0, x1, y1 = x1, y1, x0, y0
            first = math.floor((y0 - BMIN) / BIN)
            last = math.floor((y1 - BMIN) / BIN)
            for b in range(first, last + 1):
                band_lo, band_hi = BMIN + b * BIN, BMIN + (b + 1) * BIN
                a, c = max(y0, band_lo), min(y1, band_hi)
                if c <= a:
                    continue
                t = (x1 - x0) / (y1 - y0)
                put(b, x0 + t * (a - y0))
                put(b, x0 + t * (c - y0))
    return ([None if v == math.inf else v for v in lo_x], [None if v == -math.inf else v for v in hi_x])

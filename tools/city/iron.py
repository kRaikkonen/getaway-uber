# What lies in the roadway: manhole lids, valve covers, the inlets at the kerb and the patches where the street was opened and closed again.
# No survey names their places. They are put where the usual rules put them (all marked so in the provenance): manholes a hundred metres or so apart in
# a line along the street, valve covers in the street by a crossing, inlets at the kerb on the uphill side of a crosswalk and in the hollows of the gutter
# (from the lidar's slope), patches in the lanes. Always the same ones: the drawing and the ground under the wheels read this list.
import math, zlib
import numpy as np, collections
import shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
import layout as Y, scene
from layout import frame

def run(st, say):
    """lids [kind 0 manhole 1 valve, x, z, heading, sunk mm]; inlets [x, z, tx, tz along the kerb, nx, nz into the street]; patches [x, z, tx, tz, half length, half width, mm up or down]"""
    lids, inlets, patches = [], [], []; edge = st['roadway'].boundary; road = st['roadway']; shapely.prepare(road); g = st['g']; y = lambda p: float(Y.bil(g, p[0], p[1]))
    Z = [z[0].buffer(2.2) for z in st['zebra']]; ZT = STRtree(Z or [Point(1e6, 0)]); dips = STRtree([Point(d[0], d[1]).buffer(d[4] + 1.6) for d in st['relief']['dips']] or [Point(1e6, 0)]); drive = STRtree(st['drives'] or [Point(1e6, 0)]); tracks = STRtree([LineString(r).buffer(2.2) for r in st['osm']['rails']] or [Point(1e6, 0)]); plat = STRtree([p.buffer(1.) for p in st['plats']] or [Point(1e6, 0)])
    free = lambda q, *T: not any(len(t.query(q, predicate='intersects')) for t in T)
    lines = []; parts = shapely.get_parts(edge)
    cut = [LineString(c[i:i + 9]) for q in parts for c in [np.asarray(q.coords)] for i in range(0, len(c) - 1, 8)]; CT = STRtree(cut)
    def inlet(e, s, sg):
        c, t, n = frame(e, s, sg); p = Point(c + n * e['w'] / 2); j = CT.query_nearest(p, max_distance=2.5)
        if not len(j): return
        l = cut[int(j[0])]; u = l.project(p); a, b = l.interpolate(max(0, u - .4)), l.interpolate(min(l.length, u + .4)); d = np.array([b.x - a.x, b.y - a.y]); L = np.hypot(*d)
        if L < .3 or abs((d / L) @ t) < .985: return
        d /= L; q = l.interpolate(u); q = np.array([q.x, q.y]); m = np.array([-d[1], d[0]]); m = m if m @ n < 0 else -m; P = Point(q)
        if not free(P.buffer(1.), ZT, dips, drive, tracks, plat) or any(math.hypot(q[0] - o[0], q[1] - o[1]) < 9 for o in inlets): return
        inlets.append([*q, *d, *m])
    seen = []
    for e in st['edges']:
        if e['m']['t'] == 'alley' or not e['lay'] or e['len'] < 40: continue
        rng = np.random.default_rng(zlib.crc32(f"{e['p'][0][0]:.0f},{e['p'][0][1]:.0f},{e['p'][-1][0]:.0f}".encode())); L = e['len']; a, b = e['trim']; hw = e['w'] / 2; M = sorted(o for o, k in e['marks']) or [0.]; name = e['m']['n'] or ''
        gaps = [(p + q) / 2 for p, q in zip([-hw + .5] + M, M + [hw - .5]) if q - p > 2.4] or [hw * .4]; mid = lambda o: min(gaps, key=lambda v: abs(v - o))
        # manholes: the street's sewer, always on the same side of its middle
        side = 1 if zlib.crc32(name.encode()) % 2 else -1; o = mid(side * min(hw * .35, 3.2)); n_ = max(1, round((L - a - b) / 105)); done = []
        for k in range(n_):
            s = a + (L - a - b) * (k + .5) / n_ + rng.uniform(-9, 9); c, t, n = frame(e, s, 1); q = c + n * (o + rng.uniform(-.35, .35)); P = Point(q)
            if not road.contains(P.buffer(.8)) or not free(P.buffer(.7), ZT, tracks, plat) or any(math.dist(q, v) < 30 for v in seen): continue
            lids.append([0, *q, Y.head(t), rng.choice([8, 12, 16, 22])]); seen.append(tuple(q)); done.append((s, o))
            if rng.random() < .3 and hw > 6: q2 = c + t * rng.uniform(2.5, 5) + n * mid(-o); lids.append([0, *q2, Y.head(t), rng.choice([6, 10, 14])]) if road.contains(Point(q2).buffer(.8)) and free(Point(q2).buffer(.7), ZT, tracks, plat) else None
        # valve covers by the crossings
        for q_ in (0, 1):
            if (e['trim'][q_] or 0) < 3 or L < 60: continue
            for k in range(rng.integers(1, 4)):
                s = e['trim'][q_] + rng.uniform(4.5, 11); c, t, n = frame(e, s if q_ == 0 else L - s, 1); q = c + n * (rng.choice(gaps) + rng.uniform(-1., 1.)); P = Point(q)
                if road.contains(P.buffer(.5)) and free(P.buffer(.3), ZT, tracks, plat): lids.append([1, *q, Y.head(t), rng.choice([5, 9, 14])])
        # inlets: water runs down the gutter and has to be caught before the crosswalk
        for sg in ((1, -1)):
            f = lambda s: y((lambda c, t, n: c + n * (hw - .3))(*frame(e, s, sg)))
            for q_ in (0, 1):
                if e['trim'][q_] < 3: continue
                s0 = e['trim'][q_] + 5.4; up_ = f(min(s0 + 14, L * .5) if q_ == 0 else max(L - s0 - 14, L * .5)) - f(s0 if q_ == 0 else L - s0)
                if up_ > .05: inlet(e, s0 if q_ == 0 else L - s0, sg)
            S = np.arange(a + 22, L - b - 22, 4.)
            if len(S) > 4:
                h = np.array([f(s) for s in S]); k = int(np.argmin(h))
                if 0 < k < len(h) - 1 and h[max(0, k - 5)] - h[k] > .03 and h[min(len(h) - 1, k + 5)] - h[k] > .03: inlet(e, S[k], sg)
        # patches: older streets more
        for k in range(rng.poisson((L - a - b) * e['w'] / 330)):
            s = rng.uniform(a + 4, L - b - 4); j = int(rng.integers(len(gaps))); near = [v for v in done if abs(v[0] - s) < 12]; c, t, n = frame(e, s, 1); lim = sorted([-hw + .55] + M + [hw - .55]); lo = max((v for v in lim if v < gaps[j]), default=gaps[j] - 1.5) + .22; hi = min((v for v in lim if v > gaps[j]), default=gaps[j] + 1.5) - .22
            w = min((hi - lo) / 2, rng.choice([.55, .8, 1.2, 1.5])); hl = float(np.clip(rng.lognormal(.75, .55), .6, 7)); o_ = rng.uniform(lo + w, hi - w) if hi - lo > 2 * w + .02 else (lo + hi) / 2; q = c + n * o_
            if w < .4: continue
            R = Y.rect(q, t, n, -hl, hl, -w, w)
            if road.contains(R) and free(R, ZT, tracks, plat) and not any(math.dist(q, p[:2]) < hl + p[4] + .5 for p in patches[-14:]): patches.append([*q, *t, hl, w, int(rng.choice([-9, -6, -4, 5, 7]))])
    st['fprov_iron'] = dict(manholes=sum(l[0] == 0 for l in lids), valves=sum(l[0] == 1 for l in lids), inlets=len(inlets), patches=len(patches), note='only the kinds are known: places by the usual rules, not surveyed'); say('in the roadway', st['fprov_iron'])
    st['iron'] = dict(lids=lids, inlets=inlets, patches=patches); return st['iron']

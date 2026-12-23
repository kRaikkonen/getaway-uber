# OSM ways -> one clean road graph: dual carriageways merged to a centre line, crossings noded and clustered, alleys and park cuts added.
import json, math, os, collections
import numpy as np
from shapely.geometry import LineString, Point, Polygon, MultiLineString, box
from shapely.ops import unary_union, linemerge, substring
from shapely.strtree import STRtree
from shapely import prepare

ROOT = 'D:/rally/Getaway'
# The playable rectangle (x east, z south) and how far beyond it streets and houses still exist.
from area import B, EAST

def load_osm():
    s = open(f'{ROOT}/ref/prototype2d/js/slc_data.js', encoding='utf8', errors='replace').read()
    d = json.loads(s[s.index('{'):s.rindex('}') + 1])
    f = lambda p: [(float(x), -float(y)) for x, y in p]
    for k in ('roads', 'parks', 'buildings'):
        for r in d[k]: r['p'] = f(r['p'])
    d['rails'] = [f(r) for r in d['rails']]
    if EAST: east(d)
    # two landmarks the building extract lacks
    d['buildings'].append(dict(b=None, h=33, c='civic', n='Salt Lake Temple', p=[(-1874, -718), (-1818, -718), (-1818, -682), (-1874, -682)]))
    st = [p for p in d['parks'] if p['t'] == 'stadium'][0]
    d['buildings'].append(dict(b=None, h=24, c='stadium', n='Rice-Eccles Stadium', p=list(Polygon(st['p']).buffer(-6).simplify(1.).exterior.coords)[:-1]))
    return d

CUT, CUTZ = 2151., 800.                                                    # west and north of these the old extract, beyond them the later ones: the same survey, the same points
def east(d):
    import geo
    old = box(-1e5, -1e5, CUT, CUTZ if os.path.exists(geo.G + 'osm_south/street.json') else 1e5); west = lambda p: [list(g.coords) for g in parts(LineString(p).intersection(old))]; d['roads'] = [dict(r, p=q) for r in d['roads'] for q in west(r['p'])]; d['rails'] = [q for r in d['rails'] for q in west(r)]; n = 0
    for e in geo.elements('street'):
        t = e.get('tags', {}); h = t.get('highway', '')
        if e['type'] != 'way' or t.get('access') == 'no' or t.get('area') == 'yes': continue
        kind = h if h in PRIO else 'unclassified' if h.endswith('_link') else 'residential' if h == 'service' and t.get('name') and 'service' not in t and t.get('tunnel') != 'yes' else None; rail = t.get('railway') == 'light_rail'
        if not kind and not rail: continue
        p = geo.line(e)
        if len(p) < 2: continue
        for g in parts(LineString(p).difference(old)):
            if rail: d['rails'].append(list(g.coords))
            else: d['roads'].append(dict(t=kind, w={'primary': 22, 'secondary': 18, 'tertiary': 15}.get(kind, 11), n=t.get('name', '') if not h.endswith('_link') else '', p=list(g.coords))); n += 1
    print('streets from the later extract', n)
def parts(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > .5]

PRIO = dict(primary=5, secondary=4, tertiary=3, unclassified=2, residential=1, alley=0)

def densify(p, step):
    l = LineString(p); n = max(1, int(math.ceil(l.length / step)))
    return [l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]

def tangent(l, s):
    a, b = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1))
    d = np.array([b.x - a.x, b.y - a.y]); return d / (np.hypot(*d) or 1)

def collapse(ways):
    """Moves each carriageway of a pair to the middle between the two."""
    lines = [LineString(w['p']) for w in ways]; tree = STRtree(lines); out = []
    for i, w in enumerate(ways):
        l = lines[i]; n = max(1, int(math.ceil(l.length / 5))); pts = []; seps = []
        for k in range(n + 1):
            s = l.length * k / n; p = l.interpolate(s); t = tangent(l, s); best = None
            if True:
                nrm = np.array([-t[1], t[0]])
                probe = LineString([(p.x - nrm[0] * 30, p.y - nrm[1] * 30), (p.x + nrm[0] * 30, p.y + nrm[1] * 30)])
                for j in tree.query(probe):
                    if j == i: continue
                    v = ways[j]
                    if not (v['n'] == w['n'] or (v['t'] == w['t'] and v['prio'] >= 4)): continue
                    if not w['n'] and v['t'] != w['t']: continue
                    x = probe.intersection(lines[j])
                    if x.is_empty: continue
                    for q in ([x] if x.geom_type == 'Point' else [g for g in getattr(x, 'geoms', []) if g.geom_type == 'Point']):
                        o = q.distance(p)
                        if o < 2.5 or (not w['n'] and o > 21): continue
                        if abs(np.dot(tangent(lines[j], lines[j].project(q)), t)) < .85: continue
                        if best is None or o < best[0]: best = (o, q)
            if best: pts.append(((p.x + best[1].x) / 2, (p.y + best[1].y) / 2)); seps.append(best[0])
            else: pts.append((p.x, p.y)); seps.append(0)
        out.append(dict(w, p=pts, sep=float(np.median(seps)), dual=np.mean(np.array(seps) > 0)))
    return out

def conflate(ways):
    """Longest and most important first; what runs along an accepted line is dropped."""
    acc = []
    for w in sorted(ways, key=lambda w: (-w['prio'], -LineString(w['p']).length)):
        l = LineString(w['p'])
        if l.length < 1: continue
        near = [a for a in acc if a['l'].distance(l) < 8]
        keep = [l]
        if near:
            keep = []; p = densify(w['p'], 3); flag = []
            for k, q in enumerate(p):
                P = Point(q); t = tangent(l, l.project(P)); hit = False
                for a in near:
                    if a['l'].distance(P) < (8 if a['n'] == w['n'] or not w['n'] else 5):
                        s = a['l'].project(P)
                        if abs(np.dot(tangent(a['l'], s), t)) > .8: hit = True; break
                flag.append(hit)
            k = 0
            while k < len(p):
                if flag[k]: k += 1; continue
                j = k
                while j + 1 < len(p) and not flag[j + 1]: j += 1
                a, b = max(0, k - 1), min(len(p) - 1, j + 1)
                if b - a >= 2: keep.append(LineString(p[a:b + 1]))
                k = j + 1
        for g in keep:
            if g.length > 6: acc.append(dict(w, l=g, p=list(g.coords)))
    return acc

def way_back(edges, say):
    """Where the two short carriageways into a roundabout became one street, only one of them may have been found: a short wide piece with no way back within 400 m carries both."""
    import heapq
    A = collections.defaultdict(list)
    for e in edges:
        o = e['lay']['oneway'] if e['lay'] else 0
        if o != -1: A[e['a']].append((e['b'], e['len']))
        if o != 1: A[e['b']].append((e['a'], e['len']))
    ring = {k for e in edges if e['m']['n'] == 'Roundabout' for k in (e['a'], e['b'])}
    for e in edges:
        o = e['lay']['oneway'] if e['lay'] else 0
        if not o or e['w'] < 11 or e['len'] > 60 or e['m']['n'] == 'Roundabout' or not {e['a'], e['b']} & ring: continue
        u, v = (e['b'], e['a']) if o == 1 else (e['a'], e['b']); D = {u: 0.}; q = [(0., u)]
        while q:
            d, k = heapq.heappop(q)
            if k == v or d > 400: break
            for m, l in A[k]:
                if d + l < D.get(m, 1e9): D[m] = d + l; heapq.heappush(q, (d + l, m))
        if D.get(v, 1e9) > 400: y = e['lay']; n = max(1, (y['f'] + y['b']) // 2); y.update(oneway=None, f=n, b=n); say('both ways after all', e['m']['n'], [round(c) for c in e['p'][0]], e['w'])

def unfold(l):
    """Two carriageways that meet at their end were joined to one line there and back: cut where it turns."""
    if not EAST or l.length < 120 or l.bounds[2] < CUT: return [l]
    a = Point(l.coords[0])
    if a.distance(Point(l.coords[-1])) > 45: return [l]
    s = max(np.arange(0, l.length, 4.), key=lambda s: a.distance(l.interpolate(s)))
    if not 30 < s < l.length - 30: return [l]
    u, v = substring(l, 0, s), substring(l, s, l.length); gap = np.mean([v.distance(u.interpolate(t, True)) for t in np.linspace(.05, .95, 19)]); return [u, v] if gap < 26 else [l]

def build(osm, buildings):
    clip = box(B['x0'] - 80, B['z0'] - 40, B['x1'] + 60, B['z1'] + 60)
    ways = []
    for r in osm['roads']:
        g = LineString(r['p']).intersection(clip)
        for s in ([g] if g.geom_type == 'LineString' else getattr(g, 'geoms', [])):
            if s.geom_type == 'LineString' and s.length > 2: ways.append(dict(t=r['t'], w=r['w'], n=r['n'], prio=PRIO[r['t']], p=list(s.coords)))
    # one long line per name and class first, so that pairs are found along the whole street
    groups = collections.defaultdict(list)
    for w in ways: groups[(w['n'], w['t'], w['w'] if not w['n'] else 0)].append(w)
    merged = []
    for (n, t, _), ws in groups.items():
        g = linemerge(MultiLineString([w['p'] for w in ws])) if len(ws) > 1 else LineString(ws[0]['p'])
        for l in (q for q_ in ([g] if g.geom_type == 'LineString' else g.geoms) for q in unfold(q_)): merged.append(dict(t=t, w=max(w['w'] for w in ws), n=n, prio=PRIO[t], p=list(l.coords)))
    if not EAST: merged.append(dict(t='tertiary', w=15, n='Central Campus Drive', prio=3, p=[(2171, -115.5), (2174, -90), (2176, -60), (2174, -30), (2170.5, -6)]))
    acc = conflate(collapse(merged))
    # smooth the collapsed ones a little (steps where a pair begins)
    for a in acc:
        p = np.array(densify(a['p'], 6))
        if a['dual'] > .1 and len(p) > 6:
            for _ in range(12): p[1:-1] = p[1:-1] * .5 + (p[:-2] + p[2:]) * .25
        a['l'] = LineString(p)
    return acc

def node(acc, cluster=11., snap=16.):
    """Lines -> nodes and edges. Loose ends within snap of another line are pulled onto it."""
    ls = [a['l'] for a in acc]; tree = STRtree(ls)
    for i, a in enumerate(acc):
        c = list(a['l'].coords)
        for e in (0, -1):
            P = Point(c[e]); best = None
            for j in tree.query(P.buffer(snap)):
                if j == i: continue
                d = ls[j].distance(P)
                if d < snap and (best is None or d < best[0]): best = (d, j)
            if best:
                q = ls[best[1]].interpolate(ls[best[1]].project(P)); o = c[1] if e == 0 else c[-2]
                d = np.array([q.x - P.x, q.y - P.y]) if best[0] > .01 else np.array([P.x - o[0], P.y - o[1]]) * .01; L = np.hypot(*d); d = d / L * ((L if best[0] > .01 else 0) + .5)   # reach just across
                n = (P.x + d[0], P.y + d[1])
                if e == 0: c.insert(0, n)
                else: c.append(n)
        a['l2'] = LineString(c)
    u = unary_union([a['l2'] for a in acc])
    segs = [g for g in u.geoms if g.length > 1e-3]
    own = STRtree([a['l2'] for a in acc])
    key = lambda c: (round(c[0], 2), round(c[1], 2))
    par = {}
    def find(k):
        while par[k] != k: par[k] = par[par[k]]; k = par[k]
        return k
    E = []
    for g in segs:
        a, b = key(g.coords[0]), key(g.coords[-1]); par.setdefault(a, a); par.setdefault(b, b)
        m = g.interpolate(.5, normalized=True); best = None
        for j in own.query(m.buffer(.3)):
            if acc[j]['l2'].distance(m) < .05 and (best is None or acc[j]['prio'] > acc[best]['prio']): best = j
        E.append([a, b, list(g.coords), acc[best] if best is not None else dict(t='residential', w=11, n='', prio=1, dual=0, sep=0)])
    # cluster crossings (nodes of degree != 2 only) that lie within a street's width of one another
    ks = list(par); deg = collections.Counter()
    for e in E: deg[e[0]] += 1; deg[e[1]] += 1
    T = STRtree([Point(k) for k in ks])
    for i, k in enumerate(ks):
        for j in T.query(Point(k).buffer(cluster)):
            if j > i and math.dist(k, ks[j]) < cluster: par[find(k)] = find(ks[j])
    # short edges inside a crossing vanish
    for e in E:
        L = LineString(e[2]).length
        if L < cluster * 1.3 and deg[e[0]] >= 3 and deg[e[1]] >= 3: par[find(e[0])] = find(e[1])
    cl = collections.defaultdict(list); w = collections.defaultdict(float)
    for e in E:
        for k in (e[0], e[1]): w[k] += 10 ** e[3]['prio']
    for k in ks: cl[find(k)].append(k)
    pos = {r: np.average(np.array(v), axis=0, weights=[w[k] for k in v]) for r, v in cl.items()}
    out = {}
    for a, b, c, m in E:
        ra, rb = find(a), find(b)
        l = LineString(c)
        if ra == rb and l.length < 60: continue
        pts = np.array(densify(c, 4)); n = len(pts); s = np.linspace(0, l.length, n)
        # carry both ends to the cluster centre over 30 m
        for end, r in ((0, ra), (-1, rb)):
            d = pos[r] - pts[end]; f = np.clip(1 - (s if end == 0 else s[-1] - s) / min(30, l.length * .9 + .1), 0, 1); pts = pts + d[None] * (f * f * (3 - 2 * f))[:, None]
        k = (min(str(ra), str(rb)), max(str(ra), str(rb)), round(float(pts[n // 2][0]) / 25), round(float(pts[n // 2][1]) / 25))
        if k in out and out[k]['m']['prio'] >= m['prio']: continue
        out[k] = dict(a=ra, b=rb, p=pts, m=m)
    return pos, list(out.values())

def tidy(pos, edges, min_dead=70., keep=()):
    """Join edges through nodes of degree 2, drop short dead ends inside the map."""
    while True:
        adj = collections.defaultdict(list)
        for i, e in enumerate(edges): adj[e['a']].append(i); adj[e['b']].append(i)
        done = False
        for n, l in adj.items():
            if len(l) == 1:
                e = edges[l[0]]; x, z = pos[n]
                border = not (B['x0'] < x < B['x1'] and B['z0'] < z < B['z1'])
                if not border and LineString(e['p']).length < min_dead and e['m']['t'] != 'alley': edges.pop(l[0]); done = True; break
            if len(l) == 2 and l[0] != l[1] and n not in keep:
                e, f = edges[l[0]], edges[l[1]]
                if e['a'] == e['b'] or f['a'] == f['b'] or (e['m']['t'] == 'alley') != (f['m']['t'] == 'alley'): continue
                p = e['p'] if e['b'] == n else e['p'][::-1]; a = e['a'] if e['b'] == n else e['b']
                q = f['p'] if f['a'] == n else f['p'][::-1]; b = f['b'] if f['a'] == n else f['a']
                if a == b: continue
                u, v = p[-1] - p[-2], q[1] - q[0]
                if np.dot(u, v) < .92 * np.hypot(*u) * np.hypot(*v): continue
                m = e['m'] if LineString(e['p']).length > LineString(f['p']).length else f['m']
                g = dict(a=a, b=b, p=np.vstack([p, q[1:]]), m=m)
                for i in sorted(l, reverse=True): edges.pop(i)
                edges.append(g); done = True; break
        if not done: return edges

def twins(edges):
    """Two streets between the same crossings that run within 24 m of each other are one."""
    out = []
    for e in sorted(edges, key=lambda e: -e['m']['prio']):
        l = LineString(e['p']); dup = False
        for f in out:
            if {e['a'], e['b']} == {f['a'], f['b']} and max(LineString(f['p']).distance(Point(q)) for q in e['p']) < 24 and e['a'] != e['b'] and LineString(f['p']).length > 40:
                n = max(len(f['p']), 12); F, E = LineString(f['p']), l if e['a'] == f['a'] else LineString(e['p'][::-1])
                f['p'] = np.array([(np.array(F.interpolate(t, True).coords[0]) + np.array(E.interpolate(t, True).coords[0])) / 2 for t in np.linspace(0, 1, n)]); f['m'] = dict(f['m'], dual=1); dup = True; break
        if not dup: out.append(e)
    return out

def straighten(edges, pos):
    """Salt Lake's streets are straight: what strays less than 5 m from its chord is made so; curves are smoothed."""
    for e in edges:
        p = np.array(e['p'], float); a, b = p[0], p[-1]; L = np.hypot(*(b - a)); l = LineString(p)
        if e['a'] != e['b'] and L > 1:
            t = (b - a) / L; dev = np.abs((p - a) @ np.array([-t[1], t[0]])).max()
            if dev < min(7 if e['m']['dual'] > .1 else 3.2, L * .09): e['p'] = np.array(densify([tuple(a), tuple(b)], 6)); continue
        q = np.array(densify(p, 4))
        for _ in range(25): q[1:-1] = q[1:-1] * .5 + (q[:-2] + q[2:]) * .25
        e['p'] = np.array(densify(q, 5))
    return edges

def roundabout(pos, edges, near, r=17.):
    """Turns the crossing nearest to near into a ring."""
    n = min(pos, key=lambda k: math.dist(pos[k], near)); c = pos[n]; legs = [e for e in edges if n in (e['a'], e['b'])]; ends = []
    for i, e in enumerate(legs):
        p = e['p'] if e['a'] == n else e['p'][::-1]; other = e['b'] if e['a'] == n else e['a']
        k = next(k for k in range(len(p)) if math.dist(p[k], c) > r); d = p[k] - c; ang = math.atan2(d[1], d[0]); q = c + r * np.array([math.cos(ang), math.sin(ang)])
        key = ('ring', i); pos[key] = q; e['a'], e['b'] = key, other; e['p'] = np.vstack([q[None], p[k:]]); ends.append((ang, key))
    ends.sort(); m = dict(t='tertiary', w=9, n='Roundabout', prio=3, dual=0, sep=0)
    for (a, ka), (b, kb) in zip(ends, ends[1:] + ends[:1]):
        if b <= a: b += 2 * math.pi
        t = np.linspace(a, b, max(3, int((b - a) * r / 4)))
        edges.append(dict(a=ka, b=kb, p=c + r * np.stack([np.cos(t), np.sin(t)], 1), m=m, ring=True))
    del pos[n]; return c

WIDTH = dict(primary=25., secondary=19., tertiary=15.5, unclassified=11.5, residential=10.5, alley=5.2)
NAMED = {'State Street': 26., '400 South': 27.5, '500 South': 24., '700 East': 25., 'North Temple': 22., 'South Temple': 19., 'Main Street': 21., 'West Temple': 22., '200 East': 20., '500 East': 15.5, '100 South': 18.,
         '200 South': 19., '300 South': 19., '400 East': 17., '900 East': 16., '1300 East': 17., 'South Campus Drive': 20., 'Roundabout': 9.}

def widths(edges, bl):
    tree = STRtree(bl)
    for e in edges:
        l = LineString(e['p']); m = e['m']; t = m['t']
        w = NAMED.get(m['n'], WIDTH[t])
        if m['n'] == '500 South' and t == 'tertiary': w = 17.
        if m['n'] == '200 South' and l.centroid.x > 0: w = 16.
        if m['n'] == '400 South' and t == 'tertiary': w = 13.
        if not m['n'] and m['dual'] > .5: w = 13.
        # room between the houses on both sides: a pavement of 2.6 m must fit
        d = []
        for s in np.arange(12, l.length - 12, 6):
            P = l.interpolate(s); near = tree.query(P.buffer(24))
            d.append(min([bl[j].distance(P) for j in near] or [24]))
        if d and t != 'alley': w = min(w, max(8.5, 2 * (np.percentile(d, 6) - 2.8)))
        e['w'] = round(w * 2) / 2

def rays(poly, axis, off):
    x0, z0, x1, z1 = poly.bounds
    return LineString([(off, z0 - 1), (off, z1 + 1)] if axis == 0 else [(x0 - 1, off), (x1 + 1, off)])

def alleys(edges, pos, bl, small, want=46, half=3.3):
    """Straight gravel lanes through the blocks, from street to street, where no real building stands (sheds may go)."""
    roads = [LineString(e['p']) for e in edges]; RT = STRtree(roads)
    area = unary_union([l.buffer(e['w'] / 2 + .1, cap_style='flat') for l, e in zip(roads, edges)])
    blocks = [Polygon(g.exterior) for g in box(B['x0'], B['z0'], B['x1'], B['z1']).difference(area.buffer(.5)).geoms if g.area > 9000]
    T = STRtree(bl); found = []; gone = set()
    nodes = STRtree([Point(p) for p in pos.values()])
    for bi, blk in enumerate(blocks):
        x0, z0, x1, z1 = blk.bounds
        if x0 < B['x0'] + 5 or x1 > B['x1'] - 5 or z0 < B['z0'] + 5 or z1 > B['z1'] - 5: continue
        for axis in (0, 1):
            lo, hi = (x0, x1) if axis == 0 else (z0, z1)
            if hi - lo < 70: continue
            best = None
            for off in np.arange(lo + 26, hi - 26, 1.5):
                g = rays(blk, axis, off).intersection(blk)
                if g.geom_type != 'LineString' or not 60 < g.length < 330: continue
                # carry both ends to the streets' centre lines
                (ax, az), (bx, bz) = g.coords[0], g.coords[-1]; ends = []
                for (x, z), s in (((ax, az), -1), ((bx, bz), 1)):
                    pr = LineString([(x, z), (x, z + s * 22) if axis == 0 else (x + s * 22, z)]); c = None
                    for j in RT.query(pr):
                        q = pr.intersection(roads[j])
                        if not q.is_empty and q.geom_type == 'Point' and (c is None or q.distance(Point(x, z)) < c[0]): c = (q.distance(Point(x, z)), q, j)
                    ends.append(c)
                if not all(ends): continue
                a, b = (ends[0][1].x, ends[0][1].y), (ends[1][1].x, ends[1][1].y)
                if any(len(nodes.query(Point(p).buffer(24))) for p in (a, b)): continue
                strip = LineString([a, b]).buffer(half, cap_style='flat'); cost = 0; rm = []
                for j in T.query(strip):
                    if bl[j].intersects(strip):
                        if small[j] and j not in gone: cost += 40; rm.append(j)
                        else: cost = 1e9; break
                if cost > 100: continue
                cost += abs(off - (lo + hi) / 2) * .4
                if best is None or cost < best[0]: best = (cost, a, b, rm, ends)
            if best: found.append((best, axis, bi, blk.area, min(blk.bounds[2] - blk.bounds[0], blk.bounds[3] - blk.bounds[1])))
    # the big blocks first, one lane each; a second, crossing one in a few
    found.sort(key=lambda f: (-min(f[4], 150), f[0][0])); used = collections.Counter(); out = []
    for lim in (1, 2):
        for f in found:
            (c, a, b, rm, ends), axis, bi, ar, _ = f
            if len(out) >= want or used[bi] >= lim or (lim == 2 and (bi, axis) in used) or used[(bi, axis)]: continue
            used[bi] += 1; used[(bi, axis)] += 1; gone.update(rm); out.append((a, b))
    return out, gone, blocks

def insert(pos, edges, lines, t='alley', n=''):
    """Adds straight lines (ends on centre lines, may cross each other) as edges; splits what they touch."""
    for a, b in lines:
        l = LineString([a, b]); keys = []
        for q in (a, b):
            P = Point(q); near = min(pos, key=lambda k: math.dist(pos[k], q))
            if math.dist(pos[near], q) < 9: keys.append(near); continue
            i = min(range(len(edges)), key=lambda i: LineString(edges[i]['p']).distance(P)); keys.append(split(pos, edges, i, P))
        cross = []
        for i in range(len(edges)):
            if edges[i]['m']['t'] != 'alley': continue
            x = LineString(edges[i]['p']).intersection(l)
            if x.geom_type == 'Point' and x.distance(Point(a)) > 8 and x.distance(Point(b)) > 8: cross.append(x)
        cross.sort(key=lambda p: l.project(p))
        for x in cross:
            i = min((i for i in range(len(edges)) if edges[i]['m']['t'] == 'alley'), key=lambda i: LineString(edges[i]['p']).distance(x))
            keys.insert(-1, split(pos, edges, i, x))
        for u, v in zip(keys, keys[1:]):
            if u != v: edges.append(dict(a=u, b=v, p=np.array(densify([tuple(pos[u]), tuple(pos[v])], 6)), m=dict(t=t, w=5.2, n=n, prio=0, dual=0, sep=0), w=5.2))

def split(pos, edges, i, P):
    e = edges[i]; l = LineString(e['p']); s = l.project(P)
    if s < 8: return e['a']
    if s > l.length - 8: return e['b']
    k = ('s', len(pos), round(s, 1)); q = l.interpolate(s); pos[k] = np.array([q.x, q.y])
    u, v = substring(l, 0, s), substring(l, s, l.length)
    edges[i] = dict(e, a=e['a'], b=k, p=np.array(u.coords)); edges.append(dict(e, a=k, b=e['b'], p=np.array(v.coords))); return k

def service_lanes(edges, pos, bl, passages, want=110 if EAST else 70):
    """The real lanes through the blocks: paths over OSM's service ways from one street to another, clear of every building."""
    import geo
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    W = [(LineString(geo.line(e)), e['tags']) for e in geo.elements('street') if e['type'] == 'way' and e['tags'].get('highway') == 'service' and e['tags'].get('layer', '0') in ('0', '1') and e['tags'].get('tunnel') != 'yes' and len(geo.line(e)) > 1]
    W = [(l, t) for l, t in W if B['x0'] + 5 < l.bounds[0] and l.bounds[2] < B['x1'] - 5 and B['z0'] + 5 < l.bounds[1] and l.bounds[3] < B['z1'] - 5]
    key = lambda c: (round(c[0], 1), round(c[1], 1)); idx = {}; pts = []; I, J, D = [], [], []; tag = {}
    def vid(c):
        k = key(c)
        if k not in idx: idx[k] = len(pts); pts.append(k)
        return idx[k]
    for l, t in W:
        c = list(l.coords)
        for p, q in zip(c, c[1:]):
            i, j = vid(p), vid(q)
            if i != j: w = math.dist(p, q) * (1.25 if t.get('service') == 'parking_aisle' else 1.); I += [i, j]; J += [j, i]; D += [w, w]; tag[(min(i, j), max(i, j))] = t
    n = len(pts); M = coo_matrix((D, (I, J)), (n, n)).tocsr(); roads = [LineString(e['p']) for e in edges]; RT = STRtree(roads); BT = STRtree(bl); mouth = {}
    for i, p in enumerate(pts):
        P = Point(p); c = [(roads[k].distance(P), k) for k in RT.query(P.buffer(18)) if roads[k].distance(P) < edges[k]['w'] / 2 + 2.5]
        if c: mouth[i] = min(c)[1]
    ms = list(mouth); dist, pre = dijkstra(M, indices=ms, return_predecessors=True, limit=420); cand = []
    for a, i in enumerate(ms):
        for j in ms:
            if j <= i or not np.isfinite(dist[a, j]) or dist[a, j] < 55: continue
            if mouth[i] == mouth[j] or math.dist(pts[i], pts[j]) < .55 * dist[a, j] or math.dist(pts[i], pts[j]) < 50: continue
            path = [j]
            while path[-1] != i: path.append(pre[a, path[-1]])
            if any(k in mouth for k in path[1:-1]): continue
            named = np.mean([tag[(min(u, v), max(u, v))].get('service') == 'alley' or 'name' in tag[(min(u, v), max(u, v))] for u, v in zip(path, path[1:])]); passage = any(tag[(min(u, v), max(u, v))].get('tunnel') == 'building_passage' or tag[(min(u, v), max(u, v))].get('covered') == 'yes' for u, v in zip(path, path[1:]))
            cand.append((dist[a, j] * (.5 if named > .5 else 1) * (.35 if passage else 1) * (dist[a, j] / math.dist(pts[i], pts[j])), [pts[k] for k in path], [tag[(min(u, v), max(u, v))] for u, v in zip(path, path[1:])], passage))
    cand.sort(key=lambda c: c[0]); out = []; ls = []; rej = 0
    for c, p, tg, pas in cand:
        l = LineString(p)
        if len(out) >= want: break
        if any(l.distance(o) < 12 for o in ls): continue
        # smooth corners a car can take
        q = np.array(densify(p, 2.)); 
        for _ in range(10): q[1:-1] = q[1:-1] * .5 + (q[:-2] + q[2:]) * .25
        l2 = LineString(q); hit = [k for k in BT.query(l2.buffer(1.75)) if bl[k].intersection(l2.buffer(1.75)).area > .05]
        if hit and any(bl[k].difference(passages).intersection(l2.buffer(1.75)).area > .05 for k in hit): rej += 1; continue
        sf = collections.Counter(t.get('surface', '?') for t in tg).most_common(1)[0][0]; out.append((q, sf, pas)); ls.append(l)
    print('service lanes', len(out), 'of', len(cand), 'paths; blocked', rej, collections.Counter(o[1] for o in out), 'with a passage', sum(o[2] for o in out)); return out

def insert_path(pos, edges, p, m):
    keys = []
    for q in (p[0], p[-1]):
        P = Point(q); st = [i for i in range(len(edges)) if edges[i]['m']['t'] != 'alley']; near = min(pos, key=lambda k: math.dist(pos[k], q))
        if math.dist(pos[near], q) < 9: keys.append(near); continue
        i = min(st, key=lambda i: LineString(edges[i]['p']).distance(P)); keys.append(split(pos, edges, i, P))
    if keys[0] == keys[1]: return False
    q = np.vstack([np.asarray(pos[keys[0]])[None], p[1:-1], np.asarray(pos[keys[1]])[None]]); edges.append(dict(a=keys[0], b=keys[1], p=np.array(densify(q, 3.)), m=m, w=m['w'])); return True

def narrow(edges, bl, say):
    """A court between houses is no wider than the houses leave it: where no kerb was measured well, the real walls decide."""
    from shapely.strtree import STRtree
    T = STRtree(bl); n = 0
    for e in edges:
        if e['m']['t'] == 'alley' or e.get('trax'): continue                        # what stands over a street with tracks is a bridge or a platform roof
        l = LineString(e['p']); near = [bl[j] for j in T.query(l.buffer(e['w'] / 2 + 1))]; core = l.buffer(2.6, cap_style='flat'); near = [g for g in near if g.intersection(core).area < .25 * g.area]; low = 5.25 if e['w'] < 14 else .75 * e['w']; w = e['w']
        while w > low and sum(g.intersection(l.buffer(w / 2 + .3, cap_style='flat')).area for g in near) > .6: w -= .25
        if w < e['w']: e['w'] = w; n += 1
    say('streets narrowed by the houses beside them', n)

def make(bl, passages, say=print, walls=None):
    """bl: every building as it stands (nothing is taken away for a street)."""
    import streets as S
    osm = load_osm(); acc = build(osm, bl); pos, edges = node(acc); edges = twins(tidy(pos, edges)); edges = tidy(pos, edges); straighten(edges, pos); roundabout(pos, edges, (2112, 510))
    inside = lambda k: B['x0'] < pos[k][0] < B['x1'] and B['z0'] < pos[k][1] < B['z1']; stubs = [e for e in edges if not (inside(e['a']) and inside(e['b']))]; edges = [e for e in edges if inside(e['a']) and inside(e['b'])]
    room = box(B['x0'] + 3, B['z0'] + 3, B['x1'] - 3, B['z1'] - 3); stubs += [e for e in edges if not room.contains(LineString(e['p']))]; edges = [e for e in edges if room.contains(LineString(e['p']))]      # one that bends over the border between its ends
    core = box(B['x0'] + 26, B['z0'] + 26, B['x1'] - 26, B['z1'] - 26)                  # a long street that leaves the map can be driven up to its edge
    for i, e in enumerate(list(stubs)):
        if not EAST or inside(e['a']) == inside(e['b']): continue
        q = np.asarray(e['p'], float) if inside(e['a']) else np.asarray(e['p'], float)[::-1]; l = LineString(q); s = next((s for s in np.arange(0, l.length, 2.) if not core.contains(l.interpolate(s))), 0.)
        if s < 115 or l.length - s < 12: continue
        k = ('cut', i); c = l.interpolate(s); pos[k] = np.array([c.x, c.y]); u, v = (e['a'], e['b']) if inside(e['a']) else (e['b'], e['a']); edges.append(dict(e, a=u, b=k, p=np.array(substring(l, 0, s).coords))); stubs[i] = dict(e, a=k, b=v, p=np.array(substring(l, s, l.length).coords)); say('drivable to the edge', e['m']['n'], round(s))
    # streets the old extract cut off at the northern edge (lines from osm)
    for n_, t_, p_ in (('Main Street', 'tertiary', [(-1779, -816), (-1779, -867), (-1780, -960)]), ('State Street', 'secondary', [(-1540, -816), (-1540, -873), (-1540, -960)]), ('West Temple', 'tertiary', [(-2019, -812), (-2020, -853), (-2018, -960)]), ('2nd Avenue', 'residential', [(1495, -832), (1496, -854), (1833, -854), (1868, -856), (1990, -893), (2155, -941)])):
        P = Point(p_[0]); near = min((k for e in edges for k in (e['a'], e['b'])), key=lambda k: math.dist(pos[k], p_[0]))
        if any(e['m']['n'] == n_ and LineString(e['p']).distance(Point(p_[1])) < 12 for e in edges + stubs): continue
        if math.dist(pos[near], p_[0]) > 14: near = split(pos, edges, min(range(len(edges)), key=lambda i: LineString(edges[i]['p']).distance(P)), P)
        k = ('out', n_); pos[k] = np.array(p_[-1], float); m = dict(t=t_, w=WIDTH[t_], n=n_, prio=PRIO[t_], dual=0, sep=0); stubs.append(dict(a=near, b=k, p=np.array(densify(np.vstack([np.asarray(pos[near])[None], p_[1:]]), 3.)), m=m, w=m['w'])); say('street added at the edge', n_)
    widths(edges, bl); widths(stubs, bl)
    for e in edges + stubs: e['len'] = LineString(e['p']).length
    from shapely.geometry import MultiLineString
    import layout as Y, trax
    src = dict(width=S.fit_kerbs(edges + stubs, say)); S.move_nodes(pos, edges + stubs)
    for q, sf, pas in service_lanes(edges, pos, bl, passages): insert_path(pos, edges, q, dict(t='alley', w=5.2, n='', prio=0, dual=0, sep=0, sf=sf, passage=pas))
    while True:
        deg = collections.Counter(k for e in edges for k in (e['a'], e['b'])); bad = [e for e in edges if (deg[e['a']] == 1 or deg[e['b']] == 1) and LineString(e['p']).length < 90]
        if not bad: break
        edges = [e for e in edges if not any(e is b for b in bad)]
    adj = collections.defaultdict(set)
    for e in edges: adj[e['a']].add(e['b']); adj[e['b']].add(e['a'])
    seen = {}
    for s in adj:
        if s in seen: continue
        st = [s]; seen[s] = s
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen: seen[v] = s; st.append(v)
    big = collections.Counter(seen.values()).most_common(1)[0][0]; edges = [e for e in edges if seen[e['a']] == big]
    edges = tidy(pos, edges, 0, {k for e in stubs for k in (e['a'], e['b'])})
    for e in edges + stubs: e['len'] = LineString(e['p']).length; e['w'] = e.get('w') or e['m']['w']
    RL = trax.lines(osm['rails']); osm['tracks'] = RL; osm['platforms'] = PL = trax.platforms(RL); trax.divide(pos, edges, RL, split, say); trax.mark(edges + stubs, RL, True); trax.stations(edges, PL, pos, say); osm['wide'] = [LineString(e['p']).buffer(e['w'] / 2, cap_style='flat', join_style='mitre') for e in edges if e['plat'] and e['w'] > 30]; narrow(edges + stubs, walls if walls is not None else bl, say)
    src['lanes'] = S.facts(edges + stubs, say); way_back(edges, say); edges, isles = S.split_medians(pos, edges, say); trax.mark([e for e in edges if e.get('half')], RL)
    for e in edges + stubs:
        if e['lay'] and e['lay']['oneway'] == -1:                                   # one-way against our direction: turn the edge round
            e['a'], e['b'] = e['b'], e['a']; e['p'] = np.asarray(e['p'])[::-1]; y = e['lay']; y['f'], y['b'] = y['b'], y['f']; y['oneway'] = 1
            for k in ('turn', 'park', 'bike'): y[k] = {1: y[k][-1], -1: y[k][1]}
        e['marks'] = S.marks(e)
    return osm, pos, edges, stubs, isles, src

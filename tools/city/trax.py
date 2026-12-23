# The light rail as it lies: every surveyed track gets its bed in the roadway, whatever the street's own middle line does.
# Streets learn from it where their middle is taken; platforms are islands; python tools/city/trax.py checks the baked ground.
import numpy as np, math, json, gzip, sys, collections
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union, substring
from shapely.strtree import STRtree
import layout as Y
from layout import F, geoms, frame
HALF = 1.95                                                                          # half the concrete bed of one track

def lines(rails):
    fb = box(F['x0'] - 60, F['z0'] - 60, F['x1'] + 60, F['z1'] + 60); out = []
    for r in rails:
        q = LineString(r).intersection(fb); out += [g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'LineString' and g.length > 3]
    return sorted(out, key=lambda l: -l.length)

def offsets(e, T, step=6.):
    """For points along a street: offsets of the tracks that run with it."""
    l = LineString(e['p']); lim = e['w'] / 2 if e.get('half') else max(e['w'] / 2 + 1, 9.); out = []
    for s in np.arange(3, l.length - 2, step):
        c, t, n = frame(e, s, 1); o = []
        for r in T:
            if r.distance(Point(c)) > lim: continue
            for g in geoms_l(r.intersection(LineString([c - n * lim, c + n * lim]))):
                u = r.project(g); a, b = r.interpolate(max(0, u - 2)), r.interpolate(min(r.length, u + 2)); d = np.array([b.x - a.x, b.y - a.y]); L = np.hypot(*d)
                if L > .1 and abs(d @ t) / L > .93: o.append(float((np.array([g.x, g.y]) - c) @ n))
        out.append((s, o))
    return out
def geoms_l(g): return [] if g.is_empty else [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Point']

def mark(edges, T, floor=False):
    """trax: tracks run in this street; bed: the strip they take, as offsets from its middle. floor: a street with tracks is at least wide enough for them and a lane on either side."""
    for e in edges:
        e['trax'] = False; e['bed'] = None
        if e['m']['t'] == 'alley' or e.get('ring'): continue
        O = [o for s, o in offsets(e, T)]; have = [o for o in O if o]
        if len(have) < max(2, .6 * len(O)): continue
        lo, hi = float(np.percentile([min(o) for o in have], 10)) - HALF, float(np.percentile([max(o) for o in have], 90)) + HALF; e['trax'] = True
        if floor and not e.get('half'): e['w'] = max(e['w'], math.ceil(2 * (max(-lo, hi) + 3.6) * 4) / 4)
        hw = e['w'] / 2; e['bed'] = (max(lo, -hw), min(hi, hw))

def divide(pos, edges, T, split, say):
    """Where tracks join or leave a street part of the way along, the street is two pieces."""
    n = 0
    for i in range(len(edges)):
        e = edges[i]
        if e['m']['t'] == 'alley' or LineString(e['p']).length < 130: continue
        O = offsets(e, T); c = np.array([bool(o) for s, o in O]); s = np.array([s for s, o in O])
        if c.mean() < .15 or c.mean() > .92: continue
        best = max(((abs(c[:k].mean() - c[k:].mean()), k) for k in range(9, len(c) - 9)), default=(0, 0))
        if best[0] < .8: continue
        l = LineString(e['p']); split(pos, edges, i, l.interpolate(float(s[best[1]]))); n += 1
    say('streets divided where tracks join them', n)

def platforms(T):
    import geo
    out = []; U = STRtree(T)
    for e in geo.elements('street'):
        t = e.get('tags', {})
        if e['type'] != 'way' or t.get('railway') != 'platform' and t.get('public_transport') != 'platform': continue
        c = geo.line(e)
        if len(c) < 4: continue
        p = Polygon(c).buffer(0); near = [T[j] for j in U.query(p.buffer(6)) if T[j].distance(p) < 4]
        if p.area < 200 or sum(r.intersection(p.buffer(5)).length for r in near) < 40: continue
        p = max(geoms(p.difference(unary_union([r.buffer(1.62, cap_style='flat') for r in near]))), key=lambda g: g.area); out.append(p.buffer(-.15).buffer(.15))
    return out

def beds(T, plats):
    """The ground the tracks take, with what lies between two of them."""
    b = unary_union([r.buffer(HALF, cap_style='flat', join_style='round') for r in T]).buffer(2.7).buffer(-2.7); import exact; return exact.bed(b, plats)

def with_road(road, bed, plats, isles):
    """The tracks belong to the roadway, also where they have a way of their own; platforms are islands in it."""
    u = road.union(bed); u = u.union(u.buffer(1.3).buffer(-1.3).intersection(bed.buffer(6)))
    if isles: u = u.difference(unary_union(list(isles)))
    u = u.difference(unary_union(plats)) if plats else u; P = [Polygon(g.exterior, [i for i in g.interiors if Polygon(i).area > 25]) for g in geoms(u) if g.area > 40]
    return unary_union(P)

def middle(e):
    """The strip of a station street that its platform takes."""
    l = LineString(e['p']); return e.get('plat')
def stations(edges, plats, pos=None, say=print):
    """Main Street's platforms stand in the street's middle: such a block is driven as two one-way streets beside them.
    In a wide street (400 South) the block may have a crossing with a lane right at the platform: that one is cut in two as well, as nobody crosses there."""
    for e in edges: e['plat'] = None; e['cutn'] = set()
    ends = collections.defaultdict(list); wide = [e for e in edges if e.get('trax') and e['w'] > 30]
    for e in edges: ends[e['a']].append(e); ends[e['b']].append(e)
    for p in plats:
        for e in wide:
            l = LineString(e['p']); near = [k for k in (e['a'], e['b']) if p.distance(Point(pos[k])) < 16]
            if l.intersection(p.buffer(2)).length < 3 and not (near and l.distance(p) < 16 and l.distance(p.centroid) < 90): continue
            c, t, n = frame(e, l.project(p.centroid), 1); o = [float((np.asarray(q) - c) @ n) for q in p.exterior.coords]; lim = (float(np.percentile(o, 10)), float(np.percentile(o, 90)))
            if lim[1] - lim[0] > 9 or max(map(abs, lim)) > 9: continue
            cut = set()
            for k in near:
                side = {float(np.sign((np.asarray(LineString(q['p']).interpolate(12. if q['a'] == k else LineString(q['p']).length - 12.).coords[0]) - pos[k]) @ n)) for q in ends[k] if not (q.get('trax') and q['w'] > 30)}
                if len(side) < 2: cut.add(k)
                else: say('a street crosses at the end of a platform', [round(float(v)) for v in pos[k]])
            if l.intersection(p.buffer(2)).length < 3 and not cut: continue
            e['plat'] = lim; e['cutn'] |= cut
    for e in edges:
        if not e.get('trax') or e['w'] > 30: continue
        l = LineString(e['p'])
        for p in plats:
            if l.intersection(p.buffer(2)).length < 40: continue
            o = []
            for x, z in np.asarray(p.exterior.coords): c, t, n = frame(e, l.project(Point(x, z)), 1); o.append(float((np.array([x, z]) - c) @ n))
            e['plat'] = (float(np.percentile(o, 15)), float(np.percentile(o, 85)))

def mesh(M, T, bed, TRACK, YEL, plats, dy, lanes=None):
    import exact
    """One strip a track; where tracks cross or part only the rails of the lesser one. What lies between them is plain concrete."""
    fb = box(F['x0'] + .05, F['z0'] + .05, F['x1'] - .05, F['z1'] - .05); full = []; tot = rail = 0.
    for k, r0 in enumerate(T):
        for r in getattr(r0.intersection(fb), 'geoms', [r0.intersection(fb)]):
            if r.is_empty or r.geom_type != 'LineString' or r.length < 2: continue
            n = max(1, round(r.length / 3)); s = np.linspace(0, r.length, n + 1); P = np.array([r.interpolate(v).coords[0] for v in s]); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; nn = np.stack([-t[:, 1], t[:, 0]], 1); old = unary_union(full[:]) if full else Polygon()
            own = np.array([(1 if lanes is None or exact.inside(*((P[i] + P[i + 1]) / 2)) or lanes.contains(Point((P[i] + P[i + 1]) / 2)) else 2) * int(old.is_empty or old.distance(Point((P[i] + P[i + 1]) / 2)) > 3.4 - HALF) for i in range(n)]); i = 0; mine = []
            while i < n:
                j = i
                while j < n and own[j] == own[i] and j - i < 39: j += 1
                q = P[i:j + 1]; m = nn[i:j + 1]; v = s[i:j + 1] - s[i]
                for a, b in ([(-HALF, HALF)] if own[i] else [(-.81, -.62), (.62, .81)]):
                    lat = np.array([a, b]); M.strip(q[:, None] + m[:, None] * lat[None, :, None], np.full(2, dy + .002 * (k % 3)), lat, v, [[TRACK, own[i] == 2, 0, 0]])          # 1: in a junction or crossing, where the lanes' tar goes on between the rails
                if own[i]: mine.append(Polygon(np.vstack([q + m * HALF, (q - m * HALF)[::-1]])).buffer(0)); tot += v[-1]
                else: rail += v[-1]
                i = j
            full += mine
    rest = bed.intersection(fb).difference(unary_union(full))
    for g in geoms(rest):
        if g.area > .05: M.poly(g, dy - .003, [TRACK, 0 if lanes is None or exact.AREA.contains(g.representative_point()) or lanes.contains(g.representative_point()) else 1, 0, 0], 16, lambda r: np.stack([9 + r[:, 0] - 16 * math.floor(r[:, 0].min() / 16), r[:, 1] - 16 * math.floor(r[:, 1].min() / 16)], 1))
    # the yellow warning strip along the edge of a platform
    out = []
    for p in plats:
        q = p.buffer(-.02)
        for r in T:
            if r.distance(p) > 4: continue
            u = sorted(r.project(Point(c)) for c in p.exterior.coords); s = np.arange(u[0], u[-1], 4.)
            for a in s:
                b = min(a + 4., u[-1]); A, B_ = np.array(r.interpolate(a).coords[0]), np.array(r.interpolate(b).coords[0]); L = math.dist(A, B_)
                if L < 1: continue
                d = (B_ - A) / L; n = np.array([-d[1], d[0]])
                for sg in (1, -1):
                    m = (A + B_) / 2; x = LineString([m, m + n * sg * 5]).intersection(p)
                    if x.is_empty or x.length < 1.2: continue
                    o = Point(m).distance(x) + .06; z = [tuple(A + n * sg * o), tuple(B_ + n * sg * o), tuple(B_ + n * sg * (o + .6)), tuple(A + n * sg * (o + .6))]
                    if q.contains(Polygon(z).buffer(-.03)): out.append((z, YEL))
    return out, tot, rail

def check():
    """Share of the mapped tracks (a point every 10 m) that lie on a track bed of the baked ground."""
    import geo, groundbin
    from area import OUT; q = groundbin.read(OUT); x, z, tri, mat = q['x'], q['z'], q['tri'], q['mat'][:, 0]
    tri = tri[mat[tri[:, 0]] == 10]; G = STRtree([Polygon([(x[i], z[i]) for i in t]) for t in tri]); fb = box(Y.B['x0'], Y.B['z0'], Y.B['x1'], Y.B['z1']); tot = hit = 0
    for e in geo.elements('street'):
        t = e.get('tags', {})
        if e['type'] != 'way' or t.get('railway') != 'light_rail': continue
        q = LineString(geo.line(e)).intersection(fb)
        for l in getattr(q, 'geoms', [q]):
            if l.is_empty or l.length < 5: continue
            P = [l.interpolate(s) for s in np.arange(1, l.length, 10)]; ok = [len(G.query(p.buffer(.05), predicate='intersects')) > 0 for p in P]; tot += len(P); hit += sum(ok)
            if not all(ok): print('  ', t.get('name'), t.get('service', ''), e['id'], f'{sum(ok)} of {len(ok)}', [(round(p.x), round(p.y)) for p, o in zip(P, ok) if not o][:8])
    print(f'tracks on a bed: {hit} of {tot} points, {hit / max(tot, 1):.1%}')
if __name__ == '__main__': check()

# What stands a hand's breadth above or below the street, and is felt by a wheel as it is seen: kerbs lowered at crossings and drives, the
# curbs along the light rail, its platforms, raised crossings (speed tables). The game reads bumps and dips from city.json; mesh.py draws them.
import numpy as np, math, collections
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import scene, trax, exact
from layout import F, WALK, KERB, PLATFORM, geoms, frame
FLARE, LOW = .9, .1                                                                  # a lowered kerb rises over this length at either side; what is left of it (share of its height)
TABLE_H, TABLE_FLAT, TABLE_RAMP = .076, 1.7, 1.83                                    # 3 inches, 10-12 feet flat, 6 feet of ramp: the city's usual raised crossing (only the kind is mapped)
CURB_H, CURB_W = .13, .30

def ring_points(r, breaks, step=9.):
    """Resampled ring with extra points at the given stations. Returns points, stations."""
    l = LineString(r); L = l.length; c = np.asarray(r); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]); out = list(s)
    for a, b in zip(s[:-1], s[1:]):
        n = int(math.ceil((b - a) / step)); out += [a + (b - a) * k / n for k in range(1, n)]
    out += [b for b in breaks if 0 < b < L]; out = np.unique(np.round(out, 3)); keep = [0]
    for k in range(1, len(out)):
        if out[k] - out[keep[-1]] > .02: keep.append(k)
    out = out[keep]; return np.stack([np.interp(out, s, c[:, 0]), np.interp(out, s, c[:, 1])], 1), out

def share(s, iv):
    """How much of the kerb's height is left at stations s."""
    f = np.ones(len(s))
    for a, b, *_ in iv: f = np.minimum(f, LOW + (1 - LOW) * np.clip(np.maximum(a - s, s - b) / FLARE, 0, 1))
    return f

def kerbs(st, say):
    """Every ring of kerbstones: its points, its height there, where it comes down. The block lies on the left of (x, z)."""
    road = st['roadway']; fbox = box(F['x0'], F['z0'], F['x1'], F['z1']); hedge = fbox.exterior; lots = [l for l in st['lots'] if l['kind'] != 'canopy']; DR = [q.buffer(.25) for q in st['drives']]; DT = STRtree(DR)
    plats = [Polygon(p) if not hasattr(p, 'area') else p for p in st['osm']['platforms']]; ends = []
    for z in st['zebra']:
        t = z[2] if len(z) > 2 else {}
        for k in (0, -1): ends.append((Point(z[0].coords[k]), t.get('tactile_paving') == 'yes'))
    ET = STRtree([p for p, _ in ends]); out = []; n = collections.Counter(); dips = []
    for g in geoms(fbox.difference(road)):
        if g.area <= 1.5: continue
        plat = any(g.intersection(p).area > .5 * g.area for p in plats if p.distance(g) < 1); thin = g.buffer(-1.75).is_empty
        for ri, ring in enumerate([g.exterior, *g.interiors]):
            c = np.asarray(ring.coords)
            if ring.is_ccw != (ri == 0): c = c[::-1]
            line = LineString(c); L = line.length; iv = []
            if not plat:
                for l in lots:
                    f = np.array(l['front']) - np.array(l['n']) * l.get('back', WALK); P = Point(f)
                    if line.distance(P) < 1.6: s = line.project(P); w = min(l['w'] / 2 - .5, 7.); iv.append((s - w, s + w, 'drive', False))
                for j in DT.query(line):
                    x = DR[j].intersection(line)
                    for p in ([x] if x.geom_type == 'LineString' else [q for q in getattr(x, 'geoms', []) if q.geom_type == 'LineString']):
                        if p.is_empty or not 1.2 < p.length < 30: continue
                        s0, s1 = line.project(Point(p.coords[0])), line.project(Point(p.coords[-1]))
                        if s1 < s0: s0, s1 = s1, s0
                        if s1 - s0 < p.length * 1.5: iv.append((s0, s1, 'drive', False))
                if not thin:
                    for j in ET.query(line.buffer(1.8), predicate='intersects'):
                        s = line.project(ends[j][0])
                        if any(a - 1 < s < b + 1 for a, b, k, _ in iv if k == 'drive') or any(abs((a + b) / 2 - s) < 2.4 for a, b, k, _ in iv): continue
                        iv.append((s - .8, s + .8, 'walk', ends[j][1]))
            iv = sorted((max(.95, a), min(L - .95, b), k, t) for a, b, k, t in iv if b > 1. and a < L - 1. and min(L - .95, b) > max(.95, a) + .3); br = [v for a, b, _, _ in iv for v in (a - FLARE, a, b, b + FLARE)]; pts, s = ring_points(c, br)
            if len(pts) < 4: continue
            on = np.hypot(*np.diff(pts, axis=0).T); mid = (pts[:-1] + pts[1:]) / 2; edge = np.array([hedge.distance(Point(m)) < .3 for m in mid]); f = share(s, iv); out.append(dict(p=pts, s=s, f=f, edge=edge, iv=iv, plat=plat, thin=thin, area=g.area))
            for a, b, k, t in iv:
                n[k] += 1; n['with domes'] += bool(t); m = (a + b) / 2; q0, q1, q = line.interpolate(max(0, m - .5)), line.interpolate(min(L, m + .5)), line.interpolate(m); d = np.array([q1.x - q0.x, q1.y - q0.y]); d /= np.hypot(*d) + 1e-9
                if edge[min(np.searchsorted(s, m), len(edge)) - 1]: continue
                dips.append([round(float(v), 2) for v in (q.x, q.y, -d[1], d[0], (b - a) / 2, .5 if thin else 1.5 if k == 'walk' else 1.35)])
    say('kerb rings', len(out), dict(n)); return out, dips

def curbs(st, S, say):
    """The curbs between the track bed and the lanes: on the bed's edge wherever a street runs beside it, open at junctions, crossings and platforms."""
    TR, PL = st['osm']['tracks'], st['osm']['platforms']; bed = trax.beds(TR, PL); strips = []; own = []
    for e in S:
        l = LineString(e['p']); a, b = e['trim']
        if l.length - a - b < 6: continue
        strips.append(shapely.ops.substring(l, a, l.length - b).buffer(e['w'] / 2, cap_style='flat')); own.append(e)
    T = STRtree(strips); shut = unary_union([z[0].buffer(2.1, cap_style='flat') for z in st['zebra']] + [p.buffer(.7) for p in PL]); kb = st['roadway'].boundary; shapely.prepare(shut); shapely.prepare(kb); out = []; tot = 0
    for g in geoms(bed):
        for ri, r in enumerate([g.exterior, *g.interiors]):
            c = np.asarray(r.simplify(.04).coords)
            if r.is_ccw != (ri == 0): c = c[::-1]                                     # the bed on the left of (x, z)
            p, s = ring_points(c, [], 2.5); d = np.diff(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; m = (p[:-1] + p[1:]) / 2; n = np.stack([d[:, 1], -d[:, 0]], 1); o = shapely.points(m + n * .5); ok = np.zeros(len(m), bool); street = np.full(len(m), -1)
            i, j = T.query(o, predicate='within'); ok[i] = True; street[i] = j; ok &= ~shapely.intersects(shut, o) & (shapely.distance(kb, shapely.points(m)) > 1.2); ok &= np.array([not exact.inside(*q) or abs(v[0]) > .8 for q, v in zip(m, d)]); k0 = 0      # none across the rails where our bed ends
            while k0 < len(ok):
                k1 = k0
                while k1 < len(ok) and ok[k1] == ok[k0]: k1 += 1
                if ok[k0] and s[k1] - s[k0] > 6:
                    name = collections.Counter(own[j]['m']['n'] or '' for j in street[k0:k1]).most_common(1)[0][0]; q = LineString(p[k0:k1 + 1]).simplify(.03); out.append((np.asarray(q.coords), name in ('Main Street', 'South Temple'))); tot += q.length
                k0 = k1
    say('curbs along the tracks, m', round(tot), 'pieces', len(out)); return out

def tables(st, say):
    """Raised crossings, from OSM traffic_calming=table on the crossing way or its node."""
    import geo
    S = [e for e in st['edges'] + st['stubs'] if e['m']['t'] != 'alley']; T = STRtree([LineString(e['p']) for e in S]); road = st['roadway']; out = []; seen = []
    for e in sorted(geo.elements('slc') + geo.elements('street'), key=lambda e: e['type'] != 'way'):
        t = e.get('tags', {})
        if t.get('traffic_calming') not in ('table', 'hump', 'cushion', 'bump'): continue
        c = [geo.spot(e)] if e['type'] == 'node' else geo.line(e)
        if not len(c): continue
        l = LineString(c) if len(c) > 1 else Point(c[0]); p = l.centroid; j = T.nearest(p)
        x = T.geometries[j]; q = x.intersection(l) if len(c) > 1 else x.interpolate(x.project(p)); q = q if not q.is_empty and q.geom_type == 'Point' else x.interpolate(x.project(p))
        if q.distance(p) > (8 if len(c) > 1 else 3) or not road.contains(q) or any(q.distance(o) < 7 for o in seen): continue
        E_ = S[j]; s = x.project(q); L = x.length
        if s < 4 or s > L - 4: continue
        k, tt, nn = frame(E_, s, 1); hw = E_['w'] / 2 - .35; seen.append(q)
        out.append(dict(c=(q.x, q.y), t=(float(tt[0]), float(tt[1])), hw=hw, flat=TABLE_FLAT, ramp=TABLE_RAMP, h=TABLE_H, conc=t.get('surface') in ('concrete', 'paving_stones'), one=not (E_.get('lay') and E_['lay']['f'] and E_['lay']['b']), name=E_['m']['n'], osm=f"{e['type']}/{e['id']}"))
    say('raised crossings', len(out), [(round(o['c'][0]), round(o['c'][1])) for o in out]); return out

def build(st, say):
    import mesh
    S = mesh.trims(st['edges'] + st['stubs']); st['cross_paint'] = scene.crossings(st, say); R = st['relief'] = {}; R['tables'] = tables(st, say); R['rings'], R['dips'] = kerbs(st, say); R['curbs'] = curbs(st, S, say); B = []; r = lambda *a: B.append([round(float(v), 3) for v in a])
    for t in R['tables']: r(*t['c'], *t['t'], t['flat'] + t['ramp'], t['hw'] + .1, t['h'], t['ramp'], .3)          # centre, along, half length, half width, height, its slopes along and across
    for p, _ in R['curbs']:
        q = np.asarray(LineString(p).simplify(.12).coords)
        for a, b in zip(q[:-1], q[1:]):
            L = math.dist(a, b)
            if L < .1: continue
            d = (b - a) / L; n = np.array([-d[1], d[0]]); c = (a + b) / 2 + n * CURB_W / 2; r(*c, *d, L / 2 + .15, CURB_W / 2 + .35, CURB_H, .3, .35)
    for p in st['osm']['platforms']:
        q = np.asarray(p.minimum_rotated_rectangle.exterior.coords); a, b = q[1] - q[0], q[2] - q[1]
        if np.hypot(*a) < np.hypot(*b): a, b = b, a
        c = q[:4].mean(0); d = a / np.hypot(*a); r(*c, *d, np.hypot(*a) / 2, np.hypot(*b) / 2, PLATFORM - KERB, .4, .4)
    k = collections.Counter(i[2] + (' with domes' if i[3] else '') for r_ in R['rings'] for i in r_['iv'])
    R['note'] = {'kerb': 'six inches, the usual American kerb', 'kerbs lowered': dict(k) | {'where': 'drives: osm service roads; crossings: every crossing osm maps (that its kerb is lowered is the rule, not surveyed)'}, 'plates with domes': 'osm tactile_paving=yes; brick red after the reddish corners in the aerial photo', 'curbs along the tracks': 'line and yellow paint from the aerial photo; height 13 cm is the usual one, only the kind is known', 'platforms': 'height from lidar (17 to 22 cm)', 'raised crossings': 'osm traffic_calming=table; 3 inches, six feet of slope: the usual kind', 'materials beside the streets': 'osm areas and walks; else traced in the aerial photo and straightened'}
    R['bumps'] = B; say('bumps', len(B), 'dips', len(R['dips'])); return R

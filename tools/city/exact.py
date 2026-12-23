# Streets read line by line from the aerial photo (NAIP, 0.4 m) and the lidar, where the general rules are not good enough: the surroundings of
# the Trolley TRAX station. Everything here has been seen in one of the two; dashes find their place in the photo by themselves (phase()).
# What is under crowns or in shade is left out. x east, z south, metres. The data is in exact_data.py; the other modules ask here.
import numpy as np, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, substring, triangulate, transform
from layout import geoms, F
from exact_data import *
AREA = box(-640., 180., 60., 690.)
WAY = dict(n=(0., -1.), s=(0., 1.), e=(1., 0.), w=(-1., 0.))
def inside(x, z, m=0.): return AREA.bounds[0] + m < x < AREA.bounds[2] - m and AREA.bounds[1] + m < z < AREA.bounds[3] - m

def phase(l, per=12.19):
    """Where along a dashed line its dashes lie: the brightest place of a comb laid on the photo, against the tar at either side."""
    import geo
    A = geo.aerial(); s = np.arange(0, l.length, .25)
    if l.length < 20: return 0.
    P = np.array([l.interpolate(v).coords[0] for v in s]); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; n = np.stack([-t[:, 1], t[:, 0]], 1)
    at = lambda q: A[np.clip((q[:, 1] - F['z0']) * 2, 0, A.shape[0] - 1).astype(int), np.clip((q[:, 0] - F['x0']) * 2, 0, A.shape[1] - 1).astype(int)].astype(np.float32).mean(-1)
    v = np.max([at(P + n * o) for o in (-.4, 0, .4)], 0) - (at(P + n * 1.2) + at(P - n * 1.2)) / 2; v = np.clip(v, -12, 25)
    return float(np.argmax([np.mean(v[((s - a) % per) < 3.05]) for a in np.arange(0, per, .25)]) * .25)

def strip(a, b, w): a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.hypot(*d) + 1e-9; n = np.array([-d[1], d[0]]) * w / 2; return [tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)]
def pieces(l, a, b, w):
    """The line from a to b along l as quads, one for every straight part."""
    c = list(substring(l, max(a, 0), min(b, l.length)).coords); return [strip(p, q, w) for p, q in zip(c[:-1], c[1:]) if math.dist(p, q) > .02]

def paint(say):
    """Everything painted on the streets: (polygon, 0 white | 1 yellow)."""
    import roadmarks as R
    out = []; ON = {'o': (1.83, .61), 'd': (12.19, 3.05), 't': (12.19, 3.05)}
    for k, *p in LINES:
        l = LineString(p); L = l.length
        if k in 'wW': out += [(q, 0) for q in pieces(l, 0, L, .12 if k == 'w' else .2)]
        elif k == 'y': out += [(q, 1) for q in pieces(l, 0, L, .12)]
        elif k == 'Y': out += [(q, 1) for o in (.12, -.12) for q in pieces(l.offset_curve(o), 0, L + 1, .11)]
        else:
            m = l.offset_curve(.24) if k == 't' else l; per, on = ON[k]; a = phase(l) if k == 'd' else 0.
            if k == 't': out += [(q, 1) for q in pieces(l, 0, L, .11)]
            for s in np.arange(a - per, m.length, per):
                if s + on > .3 and s < m.length - .3: out += [(q, 1 if k == 't' else 0) for q in pieces(m, s, s + on, dict(t=.11, o=.2, d=.13)[k])]
    out += [(strip(a, b, .3), 0) for a, b in CROSS] + [(strip(a, b, .6), 0) for a, b in STOPS]
    for f in FILL: P = Polygon(f).buffer(0); out += [(list(t.exterior.coords)[:3], 1) for t in triangulate(P) if P.contains(t.representative_point())]
    for a, b, w in LADDER:
        a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); u = (b - a) / L; m = np.array([-u[1], u[0]]) * w / 2
        for s in np.arange(.3, L - .5, 1.22): c = a + u * s; e = c + u * .61; out.append(([tuple(c - m), tuple(e - m), tuple(e + m), tuple(c + m)], 0))
    for way, k, x, z in ARROWS: f = np.array(WAY[way]); R.put(out, R.ARROWS[(k,)], np.array([x, z], float), f, np.array([-f[1], f[0]]))
    for way, x, z in CYCLES: f = np.array(WAY[way]); R.put(out, R.CYCLE + R.BIKE_ARROW, np.array([x, z], float), f, np.array([-f[1], f[0]]))
    say('read in the photo: lines', len(LINES), 'pieces of paint', len(out)); return out

def brick():
    """The red brick pattern of the crossing to the station, in squares; the track bed between stays grey."""
    out = []
    for p in BRICK:
        P = Polygon(p).difference(unary_union([Polygon(n + s) for n, s in BEDS]).buffer(.1)).difference(box(-400, 386.6, -300, 398.4)); x0, z0, x1, z1 = P.bounds
        for g in geoms(P):
            a, b = g.bounds[1], g.bounds[3]; n = max(1, round((b - a) / 2)); out += [([(x0, a + (b - a) * i / n), (x1, a + (b - a) * i / n), (x1, a + (b - a) * (i + 1) / n), (x0, a + (b - a) * (i + 1) / n)], 9) for i in range(n)]
    return out

def bays():
    """Parking bays: their lines, their cells."""
    out, cells = [], []
    for k, a, b, s0, s1, n, col in BAYS:
        P = (lambda u, v: (u, v)) if k == 'V' else (lambda u, v: (v, u)); w = (s1 - s0) / n
        for i in range(n + 1): out.append((strip(P(a, s0 + w * i), P(b, s0 + w * i), .1), col))
        cells += [Polygon([P(a, s0 + w * i), P(a, s0 + w * (i + 1)), P(b, s0 + w * (i + 1)), P(b, s0 + w * i)]) for i in range(n)]
    for x0, z0, x1, z1 in HATCH: out += [(strip((x, z0), (x, z1), .12), 1) for x in np.linspace(x0, x1, 9)] + [(strip((x0, z), (x1, z), .12), 1) for z in (z0, z1)]
    return out, cells

def ours(g): return AREA.contains(g.centroid) and -345 < g.centroid.x < -315
def bed(b, plats=()):
    """The tracks' bed: ours in 400 South, the general one elsewhere and through the crossings."""
    u = b
    for n, s in BEDS: x = [p[0] for p in n + s]; Z = box(min(x), 380, max(x), 402); u = u.difference(Z).union(Polygon(n + s).buffer(0).intersection(Z))
    u = u.difference(unary_union([Polygon(g).buffer(.02) for g in GRAVEL])); return u.difference(unary_union(list(plats))) if len(plats) else u
def shift(x, z):
    """osm has the tracks of 400 South too far north: so much, by the masts between them, the kerbs of their bed and the platform's edges."""
    return z + float(np.interp(x, [q[0] for q in TRACKS_SOUTH], [q[1] for q in TRACKS_SOUTH])) if 370 < z < 410 else z

def span(e):
    """The part of a street that is drawn by hand: stations (from, to), or None."""
    l = LineString(e['p']); x = l.intersection(AREA)
    if e['m']['t'] == 'alley' or x.is_empty or x.length < 25: return None
    s = [l.project(Point(p)) for g in getattr(x, 'geoms', [x]) for p in (g.coords[0], g.coords[-1])]; return min(s), max(s)
def pin(st, say):
    """600 East's graph: a lane that meets a closed median joins the side it lies on; where the median is open the two sides meet."""
    E, pos = st['edges'], st['pos']; half = lambda e: e.get('half') and abs(np.mean(np.asarray(e['p'])[:, 0]) + 331) < 12
    def side(k):
        at = [(e, i) for e in E for i in (0, -1) if e['a' if i == 0 else 'b'] == k]; z = pos[k][1]
        for sg, far in ((-1, -30.), (1, 30.)):                                          # the western, the eastern side
            H = [(e, i) for e, i in at if half(e) and sg * (np.asarray(e['p'])[len(e['p']) // 2, 0] + 330.3) > 0]; O = [(e, i) for e, i in at if not half(e) and sg * (np.asarray(e['p'])[len(e['p']) // 2, 0] + 330.3) > 0]; q = (k, 'side', sg); xs = []
            for e, i in H:
                p = np.array(e['p'], float); d = np.abs(p[:, 1] - z); x = p[np.argmin(np.abs(d - 15)), 0]; p[d < 15, 0] = x; p[i, 1] = z; e['p'] = p; xs.append(x)
            x = float(np.mean(xs)); pos[q] = np.array([x, z])
            for e, i in H: e['p'][i] = pos[q]; e['a' if i == 0 else 'b'] = q
            for e, i in O: p = np.array(e['p'], float); keep = (p[:, 0] - x) * sg > .5; p = np.vstack([[pos[q]], p[keep]]) if i == 0 else np.vstack([p[keep], [pos[q]]]); e['p'] = p; e['a' if i == 0 else 'b'] = q
        del pos[k]
    def meet(k, z, reach):
        c = np.array([-330.4, z]); lanes = [(e, i) for e in E for i in (0, -1) if e['a' if i == 0 else 'b'] == k]; pos[k] = c
        for e in list(E):
            p = np.asarray(e['p'], float)
            if not half(e) or not p[:, 1].min() + 20 < z < p[:, 1].max() - 20: continue
            l = LineString(p); s = l.project(Point(p[len(p) // 2, 0], z)); q = [np.array(substring(l, a, b).segmentize(2.).coords) for a, b in ((0, s), (s, l.length))]; n = []
            for j, w in enumerate(q): u = np.clip(np.abs(w[:, 1] - z) / reach, 0, 1); u = u * u * (3 - 2 * u); w[:, 0] = c[0] + (w[:, 0] - c[0]) * u; w[-1 if j == 0 else 0] = c; n.append(w)
            i = next(i for i, f in enumerate(E) if f is e); E[i:i + 1] = [dict(e, b=k, p=n[0], len=LineString(n[0]).length, lay=dict(e['lay'], turn={1: None, -1: None})), dict(e, a=k, p=n[1], len=LineString(n[1]).length)]
        for e, i in lanes: p = np.array(e['p'], float); q = p if i == 0 else p[::-1]; q = np.vstack([[c], q[np.hypot(*(q - c).T) > 13]]); e['p'] = q if i == 0 else q[::-1]
    for z in SHUT: side(min(pos, key=lambda k: math.dist(pos[k], (-331, z))))
    for z, at, reach in OPEN: meet(min(pos, key=lambda k: math.dist(pos[k], (-331, z))), at, reach)
    for e in E: e['len'] = LineString(e['p']).length
    I = unary_union([Polygon(p) for p in map(softly, ISLES)]); say('600 East: way of the cars from its medians at least', round(min(LineString(e['p']).distance(I) for e in E if half(e)), 2))

def straight(st, say):
    """A street osm draws bent, put where its kerbs are."""
    E = st['edges'] + st['stubs']; pos = st['pos']
    for name, x, z0, z1, w in STRAIGHT:
        S = [e for e in E if e['m']['n'] == name and abs(np.asarray(e['p'])[0, 0] - x) < 12 and np.asarray(e['p'])[:, 1].min() > z0 - 9 and np.asarray(e['p'])[:, 1].min() < z1 - 60]; K = {k for e in S for k in (e['a'], e['b']) if z0 + 9 < pos[k][1] < z1}
        for e in S: p = np.array(e['p'], float); m = (p[:, 1] > z0 + 6) & (p[:, 1] < z1); p[m, 0] = x; e['p'] = p; e['w'] = w
        for k in K:
            c = np.array([x, pos[k][1]]); pos[k] = c
            for e in E:
                for i in (0, -1):
                    if e['a' if i == 0 else 'b'] != k: continue
                    p = np.array(e['p'], float); q = p if i == 0 else p[::-1]
                    if not any(e is s for s in S): far = np.hypot(*(q - c).T) > 9; sd = np.sign(q[-1, 0] - x); q = q[far & ((q[:, 0] - x) * sd > 3)]; q = np.vstack([[c], q])
                    else: q[0] = c
                    e['p'] = q if i == 0 else q[::-1]
        for e in E: e['len'] = LineString(e['p']).length
        say(name, 'straightened', len(S), 'pieces', len(K), 'crossings')

def softly(p, times=2, most=.8):
    """The outline with its corners cut twice, at most .8 m from each: a kerb laid in a curve."""
    for _ in range(times):
        q = np.asarray(p, float); d = np.roll(q, -1, 0) - q; f = np.minimum(.25, most / np.maximum(np.hypot(*d.T), 1e-6))[:, None]; p = np.stack([q + d * f, q + d * (1 - f)], 1).reshape(-1, 2)
    return p
def round_off(r):
    """Kerbs turn the corner in a bow."""
    Z = unary_union([Point(c).buffer(30) for c in CORNERS]); return r.union(r.intersection(Z.buffer(9)).buffer(5.5).buffer(-5.5).intersection(Z))

def slant(g):
    """Behind a tower the lidar saw nothing; its surface is a straight slant there from the roof's edge to the ground, and that is no building."""
    import shape, shapely; H = shape.heights()[1]; x0, z0, x1, z1 = g.bounds; i0, j0 = max(1, int((x0 - F['x0']) * 2)), max(1, int((z0 - F['z0']) * 2)); a = np.asarray(H[j0 - 1:int((z1 - F['z0']) * 2) + 2, i0 - 1:int((x1 - F['x0']) * 2) + 2], float)
    if min(a.shape) < 5: return False
    dz, dx = np.gradient(a); m = shapely.contains_xy(g.buffer(-.4), *np.meshgrid(F['x0'] + (np.arange(a.shape[1]) + i0 - .5) / 2, F['z0'] + (np.arange(a.shape[0]) + j0 - .5) / 2)); return bool(m.sum() > 8 and (np.hypot(dx, dz)[m] > 1.25).mean() > .8)

def changed(st, say):
    """What is no longer as the lidar and the photo saw it: houses pulled down, pavement that was drawn as roadway. Before the houses get their faces."""
    n = len(st['B']), len(st['live']); fill = [b['g'].buffer(.1) for b in st['B'] if b['id'][0] == 'lidar' and slant(b['g'])]; say('pieces that are only the slant between a tower and the ground', len(fill)); has = lambda g: any(g.contains(Point(p)) for p in GONE) or any(q.contains(g) for q in fill)
    st['B'] = [b for b in st['B'] if not has(b['g'])]; st['live'] = [p for p in st['live'] if not has(p)]; a = st['roadway'].area; st['roadway'] = st['roadway'].difference(unary_union([Polygon(p) for p in PAVED]))
    off = [b for b in st['B'] if '%s/%s' % b['id'] in PULLED_DOWN or '%s/%s' % b['id'] in IN_MODEL]; say('pulled down or part of a model', len(off), 'of', len(PULLED_DOWN) + len(IN_MODEL)); ids = {b['id'] for b in off}; F_ = unary_union([b['g'] for b in off]).buffer(.1)
    st['B'] = [b for b in st['B'] if b['id'] not in ids]; st['live'] = [p for p in st['live'] if not F_.contains(p)]; st['pillars'] += MODEL_POSTS; st['down'] = unary_union([b['g'] for b in off if '%s/%s' % b['id'] in PULLED_DOWN]).buffer(1.5).difference(unary_union([b['g'] for b in st['B']]))
    for b in st['B']:
        k = '%s/%s' % b['id']
        if k in BRIDGES: st['live'] = [p for p in st['live'] if not b['g'].buffer(.1).contains(p)]; b['t'] = dict(b['t'], building='bridge')      # (facts.kind makes a deck of it)
        if k not in CUT_HOUSE: continue
        q = box(*CUT_HOUSE[k]); st['live'] = [g for p in st['live'] for g in (geoms(p.difference(q)) if b['g'].buffer(.1).contains(p) else [p]) if g.area > 3]; b['g'] = b['g'].difference(q); b['vols'] = [dict(v, g=v['g'].difference(q)) for v in b['vols'] if v['g'].difference(q).area > .5]
    say('houses pulled down', n[0] - len(st['B']), 'outlines', n[1] - len(st['live']), 'roadway back to pavement m2', round(a - st['roadway'].area))

def apply(st, say):
    """Our corner of the city as it is, put over what the rules made (bake.step_data, every time)."""
    import trax
    if st.get('exact'): return
    st['exact'] = True; osm = st['osm']; mv = lambda g: transform(lambda x, z: (x, np.array([shift(a, b) for a, b in zip(np.atleast_1d(x), np.atleast_1d(z))])), g); old_p = [p for p in st['plats'] if AREA.contains(p)]; old_i = [g for g in st['isles'] if ours(g)]
    osm['rails'] = [list(mv(LineString(r).segmentize(6.)).coords) if LineString(r).intersects(AREA) else r for r in osm['rails']]; osm['tracks'] = [mv(r.segmentize(6.)) if r.intersects(AREA) else r for r in osm['tracks']]
    st['plats'] = osm['platforms'] = [mv(p) if AREA.contains(p) else p for p in osm['platforms']]; pin(st, say); straight(st, say); st['isles'] = [g for g in st['isles'] if not ours(g)] + [Polygon(p).buffer(0) for p in map(softly, ISLES)]
    r = st['roadway'].union(unary_union(old_p + old_i).buffer(.05)); r = r.union(trax.beds(osm['tracks'], st['plats']).intersection(AREA)).difference(unary_union([Polygon(p).buffer(0) for p in ROAD_CUT])).union(unary_union([Polygon(p).buffer(0) for p in ROAD_ADD])); r = round_off(r).difference(unary_union([Polygon(p).buffer(0) for p in GRAVEL + ISLES] + [p for p in st['plats'] if AREA.contains(p)]))
    st['roadway'] = unary_union([Polygon(g.exterior, [i for i in g.interiors if Polygon(i).area > 12]) for g in geoms(r) if g.area > 40])
    trax.mark([e for e in st['edges'] + st['stubs'] if e.get('trax') and LineString(e['p']).intersects(AREA)], osm['tracks']); n = 0
    for e in st['edges'] + st['stubs']:
        s = span(e)
        if s is None: continue
        L = LineString(e['p']).length; n += 1
        if s[0] < 14 and s[1] > L - 14: e['marks'] = []; e['hand'] = None
        else: e['hand'] = s                                                             # the table draws its lines up to our edge
    U = st['U']; C = bays()[1]; isl = unary_union([box(*q) for q in BEDS_LOT]); solid = unary_union([p for p in st['live'] if p.intersects(AREA)]); lots = unary_union([c.buffer(.35, join_style='mitre') for c in C]).difference(st['roadway'].buffer(.5)).difference(solid)
    U['asphalt'] = U['asphalt'].union(lots).difference(isl); U['plants'] = U['plants'].union(isl).union(unary_union([Polygon(g).buffer(0) for g in GRAVEL])); U['concrete'] = U['concrete'].difference(isl).union(unary_union(st['plats'])); U['drivec'] = U['drivec'].difference(isl)
    for k, p in GROUND:
        p = Polygon(p)
        for j in U: U[j] = U[j].difference(p)
        U[k] = U[k].union(p)
    say('drawn from the photo:', n, 'streets,', len(C), 'bays,', len(ISLES), 'medians; roadway', round(st['roadway'].area))

def flex():
    """Where the yellow posts stand: on the outer kerbs, [x, z] in rows."""
    out = []
    for a, b in FLEX:
        n, s = next((n, s[::-1]) for n, s in BEDS if n[0][0] < a + 1.5 and n[-1][0] > b - 1.5)
        for q, d in ((n, .11), (s, -.11)): x = np.arange(a, b, 2.2); out.append([[float(u), float(np.interp(u, [v[0] for v in q], [v[1] for v in q]) + d)] for u in x])
    return out
NOTE = 'x -640..60, z 180..690 (round the Trolley TRAX station): lines, arrows, crossings, medians, track bed, bays, signal arms and catenary masts read one by one in the aerial photo (NAIP) and the lidar; arrows under waiting cars and the dashes inside the middle lane by the manual'

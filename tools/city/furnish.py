# Everything that stands in the streets, where the surveys have it: trees (OSM's surveyed ones and the lidar's crowns), lamps, signals, stop
# signs, bus stops, benches, bins ... from OSM; poles the lidar saw. What no survey holds and the game needs (light in streets whose lamps
# nobody mapped) is set at a plain even spacing and counted as 'default'.
import numpy as np, math, collections, os, json, functools
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree
import layout as Y, roads as R, geo, shape, treewalls, exact
from layout import F, WALK, KERB, frame, head
from roads import B

def lin(r, g, b): return [((v / 255) ** 2.2) for v in (r, g, b)]
LED, WARM, GLOBE = (1., .94, .88), (1., .86, .68), (1., .86, .68)
RED = ('Acer', 'Liquidambar', 'Quercus rubra', 'Pyrus', 'Prunus'); GOLD = ('Gleditsia', 'Fraxinus', 'Ulmus', 'Tilia', 'Ginkgo', 'Populus', 'Platanus', 'Celtis', 'Zelkova', 'Koelreuteria')
NEEDLE = ('Pinus', 'Picea', 'Abies', 'Juniperus', 'Cedrus', 'Thuja', 'Pseudotsuga', 'Sequoiadendron', 'Taxus', 'Calocedrus')

def crowns(st, say):
    """Tree tops in the lidar's canopy: x, z, height, crown radius, and the aerial photo's colour there."""
    h = np.asarray(shape.heights()[1]); r = np.asarray(shape.planes()[3]); M = np.load(geo.C + 'model.npy', mmap_mode='r'); D = np.load(geo.C + 'delit.npy', mmap_mode='r'); SH = np.load(geo.C + 'shadow.npy', mmap_mode='r')
    roof = ~np.isnan(np.asarray(M)); rough = ndi.maximum_filter(np.minimum(r, 3.), 3) > .22; can = (h > 2.6) & (h < 36) & rough & ~ndi.binary_dilation(roof, iterations=1); can = ndi.binary_opening(can, np.ones((2, 2))); road = st['sdf'].repeat(2, 0).repeat(2, 1) > 3.2; low = ndi.gaussian_filter(np.where(can, h, 0).astype(np.float32), 1.5)
    can &= ~(road & (h < 5)); lab, n = ndi.label(can, np.ones((3, 3))); area = np.bincount(lab.ravel())[lab] * .25; can &= area > 3.
    P, H = [], []
    for lo, hi, w in ((3., 6, 7), (6, 11, 11), (11, 17, 15), (17, 40, 19)): k = np.hypot(*np.mgrid[-(w // 2):w // 2 + 1, -(w // 2):w // 2 + 1]) <= w / 2; m = (low == ndi.maximum_filter(low, footprint=k)) & (low > lo * .82) & (low <= hi * .82) & can; q = np.argwhere(m); P.append(q); H.append(ndi.maximum_filter(np.where(can, h, 0), 5)[m])
    P = np.concatenate(P); H = np.concatenate(H); o = np.argsort(-H); P, H = P[o], H[o]; T = cKDTree(P); keep = np.ones(len(P), bool)
    for i in range(len(P)):
        if keep[i]:
            for j in T.query_ball_point(P[i], (1.1 + .15 * H[i]) * 2): keep[j] &= j <= i
    P, H = P[keep], H[keep]; c = np.argwhere(can); d, who = cKDTree(P).query(c, distance_upper_bound=18); ok = np.isfinite(d); who, c, d = who[ok], c[ok], d[ok]; lim = (1.6 + .33 * H[who]) * 2; ok = d < lim; A = np.bincount(who[ok], minlength=len(P)) * .25; rad = np.clip(np.sqrt(A / math.pi) * 1.08, .8, 8.5)
    x, z = F['x0'] + (P[:, 1] + .5) / 2, F['z0'] + (P[:, 0] + .5) / 2; ok = (A > 4.5) & (H > 3.2); say('crowns in the lidar', int(ok.sum())); return x[ok], z[ok], H[ok], rad[ok]

@functools.lru_cache
def photo(): return np.load(geo.C + 'delit.npy', mmap_mode='r')
def tone(x, z, rad):
    """What the photo of that autumn shows of a crown: 0 green .. 1 rust, and how dark and green (needles)."""
    D = photo(); H1, W1 = D.shape[:2]; k = max(1, int(rad * .6)); i, j = int(x - F['x0']), int(z - F['z0']); q = np.asarray(D[max(0, j - k):j + k + 1, max(0, i - k):i + k + 1]).reshape(-1, 3)
    if not len(q): return .4, 0.
    c = np.median(q, 0); s = c.sum() + 1e-4; rg = c[0] / (c[1] + 1e-4); sat = (max(c[0], c[1]) - c[2]) / s * 3; t = np.interp(rg, [.75, .92, 1.08, 1.25, 1.5, 1.9], [.05, .22, .45, .6, .8, .97]); needle = 1. if rg < .93 and s / 3 < .075 else 0.; return float(t), needle

def run(st, say=print):
    rng = np.random.default_rng(11); edges, pos, live, road = st['edges'], st['pos'], st['live'], st['roadway']; prov = st['fprov'] = collections.OrderedDict()
    T = STRtree(live); lotp = [l['poly'] for l in st['lots']]; LT = STRtree(lotp) if lotp else None; mouths = [Y.rect(np.array(l['front']) - np.array(l['n']) * l.get('back', WALK), np.array(l['t']), np.array(l['n']), -l['w'] / 2 - 1, l['w'] / 2 + 1, -.5, l.get('back', WALK) + 1) for l in st['lots'] if l['kind'] != 'canopy']; MT = STRtree(mouths)
    in_road, by_road, by_kerb = prep(road), prep(road.buffer(.3)), prep(road.buffer(4.5))                # asked tens of thousands of times
    def way(p): q = Point(p['x'], p['z']); l = min((LineString(e['p']) for e in edges), key=lambda l: l.distance(q)); return LineString([q, l.interpolate(l.project(q))]).buffer(2.2)
    al = st['drives']; brk = [Point(p['x'], p['z']).buffer(7) for p in st['pois'] if p['kind'] == 'breaker']; BT = STRtree(brk); clear = [Point(p['x'], p['z']).buffer(4) for p in st['pois'] if p['kind'] == 'hide'] + [way(p) for p in st['pois'] if p['kind'] == 'fuel']; CT = STRtree(clear); cell = collections.defaultdict(list)
    def near(x, z, r): i, j = int(x // 8), int(z // 8); return any(math.hypot(x - a, z - b) < r for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in cell[(i + u, j + v)])
    def put(x, z): cell[(int(x // 8), int(z // 8))].append((x, z))
    alt = STRtree(al); inside = lambda x, z, m=1.: B['x0'] + m < x < B['x1'] - m and B['z0'] + m < z < B['z1'] - m
    def free(x, z, wall=.3, r=.6):
        p = Point(x, z)
        if any(live[j].distance(p) < wall for j in T.query(p.buffer(wall + .1))) or by_road.intersects(p): return False
        if any(mouths[j].contains(p) for j in MT.query(p)) or any(brk[j].contains(p) for j in BT.query(p)) or any(clear[j].contains(p) for j in CT.query(p)) or any(lotp[j].buffer(.5).contains(p) for j in LT.query(p)): return False
        return not any(al[j].contains(p) for j in alt.query(p)) and not near(x, z, r)
    def settle(x, z, wall=.3, r=.6, most=3.):
        """The mapped place, or the nearest free one within a few metres (a point drawn on the kerb belongs behind it)."""
        for d in np.arange(0, most + .1, .5):
            for a in np.arange(0, 6.28, .7) if d else (0,):
                q = (x + d * math.cos(a), z + d * math.sin(a))
                if free(*q, wall, r): return q
        return None
    y = lambda x, z: float(Y.bil(st['g'], x, z)) + (0 if st['sdf'][min(max(int(z - F['z0']), 0), Y.H1 - 1), min(max(int(x - F['x0']), 0), Y.W1 - 1)] > 0 else KERB); ST = [e for e in edges if e['m']['t'] != 'alley']; SL = [LineString(e['p']) for e in ST]; SI = STRtree(SL)
    def street(x, z):
        p = Point(x, z); c = [(SL[j].distance(p) - ST[j]['w'] / 2, j) for j in SI.query(p.buffer(45))]
        if not c: return None
        d, j = min(c); s = SL[j].project(p); c, t, n = frame(ST[j], s, 1); sg = 1 if np.dot(np.array([x, z]) - c, n) > 0 else -1; return ST[j], s, d, t, n * sg, c
    lamps, sig, trees, poles, small, light, stops = [], [], [], [], [], [], []; E = geo.elements('slc'); tag = lambda k, v: [e for e in E if e.get('tags', {}).get(k) == v]
    names = st['names_index']
    # ---- signals: a crossing of streets is signalled if OSM has a signal on it. One mast per approach at its far right corner.
    sn = np.array([geo.spot(e) for e in E if e['type'] == 'node' and 'traffic_signals' in e['tags'].get('highway', '')]); adj = collections.defaultdict(list); st['signal'] = set()
    for e in edges + st['stubs']: adj[e['a']].append((e, 0)); adj[e['b']].append((e, 1))
    KS = [k for k, l in adj.items() if len({id(e) for e, q in l if e['m']['t'] != 'alley'}) >= 3]; KP = np.array([pos[k] for k in KS]); d, who = cKDTree(KP).query(sn)
    for i in np.unique(who[d < 34]): st['signal'].add(KS[i])
    # a street that comes in as two strands, or two signals of one crossing, must not get two masts that face the same way side by side
    twin = lambda m, h: any(math.hypot(m[0] - o[0], m[1] - o[2]) < 14 and math.cos(h - o[3]) > .85 for o in sig)
    def crossing(c, t, own):                                                              # the name of the street that comes in there; none if there is none: such a signal has no sign
        for k in sorted((k for k in adj if math.dist(pos[k], c) < 20), key=lambda k: math.dist(pos[k], c)):
            for e, q in adj[k]:
                p = np.asarray(e['p'])[::-1] if q else np.asarray(e['p']); v = p[min(len(p) - 1, 4)] - p[0]
                if e['m']['t'] != 'alley' and e['m']['n'] and e['m']['n'] != own and abs(v @ t) < .8 * np.hypot(*v): return e['m']['n']
        return ''
    ph = 0; b_ = road.boundary
    def out_of_road(x, z):                                                              # to the kerb, if the plan has it in the street
        if not road.contains(Point(x, z)) or road.boundary.distance(Point(x, z)) < 1e-6: return x, z
        q = b_.interpolate(b_.project(Point(x, z))); u = np.array([q.x - x, q.y - z]); u = u / (np.hypot(*u) or 1); return q.x + u[0] * .5, q.y + u[1] * .5
    for way, x, z, arm, across in exact.SIGNALS:                                         # read one by one (exact_data.py)
        f = np.array(exact.WAY[way]); r = np.array([-f[1], f[0]]); (x, z), was = out_of_road(x, z), (x, z); put(x, z); c = min(range(len(exact.CORNERS)), key=lambda i: math.dist(exact.CORNERS[i], (x, z)))
        sig.append([x, y(x, z), z, head(f), arm, (c * 3 + 1) % 7, 0 if abs(f[0]) > abs(f[1]) else 1, names.get('st:' + across, -1)]); light.append(dict(k='traffic', x=x - r[0] * arm * .7, y=y(x, z) + 5.6, z=z - r[1] * arm * .7, r=1, g=.35, b=.12, i=.10, reach=9))
    for k in sorted(st['signal'], key=str):
        l = [(e, q) for e, q in adj[k] if e['m']['t'] != 'alley']; c = np.asarray(pos[k]); dirs = []
        if not inside(*c) or any(math.dist(c, q) < 45 for q in exact.CORNERS): continue
        for e, q in l: p = np.asarray(R.densify(e['p'], 3)); p = p[::-1] if q else p; j = min(len(p) - 1, 8); v = p[j] - p[0]; dirs.append((v / (np.hypot(*v) or 1), e, q))
        ph += 1
        for d_, e, q in dirs:
            y_ = e['lay']; arrive = (y_['b'] if q == 0 else y_['f']) if y_ else 1
            if not arrive: continue
            hw = e['w'] / 2; f = -d_; r = np.array([-f[1], f[0]]); across = max([o['w'] for g, o, _ in dirs if abs(np.dot(g, d_)) < .6] or [12]); m = None
            for u in np.arange(across / 2 + 1., across / 2 + 11, .6):
                for v in np.arange(hw * .6 + .9, hw + 9, .5):
                    p = c + f * u + r * v
                    if free(p[0], p[1], .4, 1.): m = p; break
                if m is not None: break
            if m is None or twin(m, head(f)): continue
            put(*m); arm = max(4, min(11., v - hw * .2)); nm = next((o['m']['n'] for g, o, _ in dirs if abs(np.dot(g, d_)) < .6 and o['m']['n']), ''); sig.append([m[0], y(*m), m[1], head(f), arm, ph % 7, 0 if abs(f[0]) > abs(f[1]) else 1, names.get('st:' + nm, -1)])
            light.append(dict(k='traffic', x=m[0] - r[0] * arm * .7, y=y(*m) + 5.6, z=m[1] - r[1] * arm * .7, r=1, g=.35, b=.12, i=.10, reach=9))
    # signals between two streets (a crossing on foot, a car park's way out) and at the map's edge: a mast at the far right for each way of travel
    M0 = np.array([[s[0], s[2]] for s in sig]); left = [p for p in sn if inside(*p, 1) and np.hypot(*(M0 - p).T).min() > 33]; st['midcross'] = []; nm = 0
    while left:
        g = [q for q in left if math.dist(q, left[0]) < 45]; left = [q for q in left if not any(q is o for o in g)]; c = np.mean(g, 0); s = street(*c)
        if not s: say('signal without a street', c.round()); continue
        e, at, d, t, nn, m0 = s; at = min(max(at, 6.), max(6., e['len'] - 6.)); m0, t, n = frame(e, at, 1); y_ = e['lay'] or dict(f=1, b=1); hw = e['w'] / 2; bed = e.get('bed') or (0, 0); one = 0 if y_['f'] and y_['b'] else 1 if y_['f'] else -1; ph += 1; nm += 1
        st['midcross'].append([m0[0], m0[1], hw, t[0], t[1], one, max(0., bed[1]) or e.get('mid', 0.), max(0., -bed[0]) or -e.get('mid', 0.)])
        for sg in (1, -1):
            if one and sg != one: continue
            f = t * sg; r = n * sg; m = None
            for wall, gap in ((.4, 1.), (.15, .5), (.02, .25)):
                for u in np.arange(2.6, 14, .6):
                    for v in np.arange(hw + .7, hw + 6, .5):
                        p = m0 + f * u + r * v
                        if inside(p[0], p[1], .5) and free(p[0], p[1], wall, gap): m = p; break
                    if m is not None: break
                if m is not None: break
            if m is None: say('no room for a signal mast at', m0.round()); continue
            if twin(m, head(f)): continue
            put(*m); arm = max(4, min(11., v - hw * .2)); sig.append([m[0], y(*m), m[1], head(f), arm, ph % 7, 0 if abs(f[0]) > abs(f[1]) else 1, names.get('st:' + crossing(m0, t, e['m']['n']), -1)]); light.append(dict(k='traffic', x=m[0] - r[0] * arm * .7, y=y(*m) + 5.6, z=m[1] - r[1] * arm * .7, r=1, g=.35, b=.12, i=.10, reach=9))
    prov['signals'] = f'{len(st["signal"])} signalled crossings of streets, {nm} signals between streets (osm); mast at the far right corner of each approach (standard)'
    # ---- stop signs: at the right kerb where the way enters a crossing
    n = 0
    for e in tag('highway', 'stop'):
        x, z = geo.spot(e); s = street(x, z)
        if not s or not inside(x, z): continue
        ed, at, d, t, nn, c = s; L = ed['len']; to_b = at > L / 2; f = t if to_b else -t; r = np.array([-f[1], f[0]]); q = c + r * (ed['w'] / 2 + .7); q = settle(q[0], q[1], .3, .5, 2.5)
        if q: put(*q); small.append([q[0], y(*q), q[1], head(-f), 4]); stops.append((ed, 1 if to_b else 0)); n += 1
    st['stopsigns'] = stops; prov['stop signs'] = f'{n} (osm)'
    # ---- lamps
    def lamp(x, z, kind, h, arm, col, i, reach, hd=None):
        if any(math.hypot(x - o[0], z - o[2]) < 1.3 for o in lamps): return      # surveyed twice
        s = street(x, z); hd = hd if hd is not None else head(-s[4]) if s and s[2] < 14 else 0.; lamps.append([x, y(x, z), z, hd, kind, h, arm]); put(x, z); L = np.array([x, z]) + np.array([math.sin(hd), -math.cos(hd)]) * arm; light.append(dict(k='street', x=L[0], y=y(x, z) + h, z=L[1], r=col[0], g=col[1], b=col[2], i=i, reach=reach))
    n0 = 0
    for e in tag('highway', 'street_lamp'):
        if e['type'] != 'node' or e['tags'].get('fixme'): continue
        x, z = geo.spot(e)
        if not inside(x, z, .5): continue
        s = street(x, z); q = settle(x, z, .25, .8) or settle(x, z, .05, .3, 9.)
        if not q and not road.contains(Point(x, z)): q = (x, z)                          # in a court or on a deck: where the map has it
        if not q: b = st['roadway'].boundary; c = b.interpolate(b.project(Point(x, z))); d = np.array([c.x - x, c.y - z]); q = tuple(np.array([c.x, c.y]) + d / (np.hypot(*d) or 1) * .5); say('lamp in a street drawn wider than it is: to its kerb', round(x), round(z), round(float(math.dist(q, (x, z))), 1))   # none is left out
        tall = s and s[2] < 3.2 and s[0]['w'] > 14 and e['tags'].get('lamp_mount') != 'straight_mast' or e['tags'].get('lamp_mount') == 'bent_mast'
        lamp(q[0], q[1], 0 if tall else 1, 9.2 if tall else 4.6, 2.6 if tall else 0, LED if tall else WARM, 1., 30 if tall else 16); n0 += 1
    # the city's old-style clusters: seen in street-level video on Main Street, 200 South, South Temple and around City Creek, every 20-25 m on both pavements
    globe = lambda e, c: c[0] < -1290 and (e['m']['n'] in ('Main Street', '200 South', 'South Temple') or -2045 < c[0] < -1520 and -600 < c[1] < -300) and e['m']['t'] != 'alley'
    ng = 0
    for l in lamps:
        s = street(l[0], l[2])
        if l[4] == 1 and s and s[2] < 9 and globe(s[0], s[5]): l[4] = 3
    for e in ST:
        c0 = e['p'][len(e['p']) // 2]
        if not globe(e, c0): continue
        for sg in (1, -1):
            for s in np.arange(9, e['len'] - 6, 22.5):
                c, t, nn = frame(e, s, sg); p = c + nn * (e['w'] / 2 + .9)
                if any(math.hypot(p[0] - l[0], p[1] - l[2]) < 14 for l in lamps): continue
                p = settle(p[0], p[1], .3, 1., 2.5)
                if p and inside(*p, 2): lamp(p[0], p[1], 3, 4.5, 0, GLOBE, 1., 16); ng += 1
    # poles the lidar saw: first the lines of utility poles, what is left may be lamps
    import poles as pl
    line = pl.rows(st, [(l[0], l[2]) for l in lamps] + [(g[0], g[2]) for g in sig], say); LP_ = cKDTree(np.array([q[:2] for r, _ in line for q in r] or [(1e6, 1e6)]))
    h = np.asarray(shape.heights()[1]); ring = np.hypot(*np.mgrid[-5:6, -5:6]); low = ndi.percentile_filter(h, 80, footprint=(ring > 1.9) & (ring < 4.7)); pk = (h == ndi.maximum_filter(h, 7)) & (h > 6.2) & (h < 14) & (low < .9); q = np.argwhere(pk); Q = np.stack([F['x0'] + (q[:, 1] + .5) / 2, F['z0'] + (q[:, 0] + .5) / 2, h[pk]], 1); tr = np.array([geo.spot(e) for e in tag('natural', 'tree') if e['type'] == 'node']); d, _ = cKDTree(tr).query(Q[:, :2]); Q = Q[d > 2.2]; n1 = 0
    for x, z, hh in Q:
        if not inside(x, z, 3) or LP_.query((x, z))[0] < 4.: continue
        s = street(x, z)
        if s and -4.5 < s[2] < 3.4 and hh > 6.8:                                        # over the kerb: a lamp's arm, or a signal's mast
            if any(math.hypot(x - l[0], z - l[2]) < 14 for l in lamps[-9999:]) or any(math.hypot(x - g[0], z - g[2]) < 13 for g in sig): continue
            c = s[5] + s[4] * (s[0]['w'] / 2 + .9); c = settle(c[0], c[1], .25, 1., 2.)
            if c: lamp(c[0], c[1], 0 if s[0]['w'] > 13 else 2, 9.2 if s[0]['w'] > 13 else 7.6, 2.6 if s[0]['w'] > 13 else 1.9, LED, 1., 30 if s[0]['w'] > 13 else 24); n1 += 1
    nr = 0                                                                               # the acorn lamps of 400 South near the Trolley station
    for name, x0, x1, sp in exact.ROWS:
        for e in ST:
            if e['m']['n'] != name: continue
            for sg in (1, -1):
                if e.get('half') and sg != 1: continue                                     # its other side is the tracks'
                for s in np.arange(sp / 2, e['len'], sp / 5):
                    c, t, nn = frame(e, s, sg); p = c + nn * (e['w'] / 2 + .95)
                    if not x0 < p[0] < x1 or any(math.hypot(p[0] - l[0], p[1] - l[2]) < sp - 5.2 for l in lamps) or any(math.hypot(p[0] - g[0], p[1] - g[2]) < 7 for g in sig): continue
                    p = settle(p[0], p[1], .3, .8, 1.6)
                    if p and inside(*p, 2): lamp(p[0], p[1], 1, 4.6, 0, WARM, 1., 16); nr += 1
    # lamps nobody mapped: an even row
    n2 = 0; LP = lambda: cKDTree(np.array([[l[0], l[2]] for l in lamps]))
    K = LP()
    for e in ST:
        hw = e['w'] / 2; big = e['w'] > 14; sp = 52. if big else 62.; side = 1 if int(abs(e['p'][0][0]) + abs(e['p'][0][1])) % 2 else -1
        if e['lay'] and e['lay']['oneway']: side = 1
        for k, s in enumerate(np.arange(16, e['len'] - 10, sp)):
            c, t, nn = frame(e, s, side if not big or (e['lay'] and e['lay']['oneway']) else (1 if k % 2 else -1)); p = c + nn * (hw + .9)
            if K.query(p)[0] < 38: continue
            p = settle(p[0], p[1], .3, 1.2, 3.)
            if p and inside(*p, 2): lamp(p[0], p[1], 0 if big else 2, 9.2 if big else 7.6, 2.6 if big else 1.9, LED, 1., 30 if big else 26); n2 += 1
    prov['lamps'] = f'{n0} osm, {ng} globe clusters at the spacing seen in street video, {n1} lidar poles at the kerb, {nr} acorn lamps of 400 South from 500 East on, about every 25 m as photographs show them, {n2} default spacing (none mapped there)'
    # utility poles in their rows, with the wires the lidar saw between them
    nw = back = 0
    for r, w in line:
        ROW = []; xy = np.array([q[:2] for q in r])
        for k, (x, z, hh, was) in enumerate(r):
            if not inside(x, z, 2): continue
            p = Point(x, z)
            if by_road.intersects(p): e = road.boundary.interpolate(road.boundary.project(p)); u = np.array([e.x - x, e.y - z]); L_ = np.hypot(*u); u = u / max(L_, 1e-6) * (L_ + .7); (x, z) = (x + u[0], z + u[1]) if L_ < 2.5 else (None, None)
            if x is None: continue
            for e_ in edges:                                                      # a lane has to stay wide enough for a car
                l_ = LineString(e_['p']) if e_['m']['t'] == 'alley' and abs(e_['p'][0][0] - x) + abs(e_['p'][0][1] - z) < e_['len'] + 9 else None
                if l_ is not None and (D_ := l_.distance(Point(x, z))) < 2.1: o_ = l_.interpolate(l_.project(Point(x, z))); u = np.array([x - o_.x, z - o_.y]) / max(D_, 1e-6) if D_ > .05 else np.array([1., 0.]); x, z = o_.x + u[0] * 2.2, o_.y + u[1] * 2.2
            if by_road.intersects(Point(x, z)): continue                          # no room beside the lane: the line spans over it
            d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; ROW.append([x, y(x, z), z, head(d / np.hypot(*d)), round(float(np.clip(hh, 8.5, 24)), 1)]); put(x, z); nw += was; back += not was
        if len(ROW) >= 2: poles.append(ROW)
    prov['utility poles'] = f'{nw} in {len(poles)} lines (place, height and wires from lidar), {back} put back where a tree hides one; how many cross-arms and wires, and which pole carries a transformer, is the usual pattern'
    # ---- the light rail's wires over the surveyed tracks; their poles between the two (seen on Main Street), 36 m apart
    from shapely.ops import linemerge
    tr = linemerge(unary_union([LineString(r) for r in st['osm']['rails']]).intersection(box(F['x0'] + 2, F['z0'] + 2, F['x1'] - 2, F['z1'] - 2))); tr = [l for l in getattr(tr, 'geoms', [tr]) if l.length > 12]; wire = []; masts = []; near_x = cKDTree(KP)
    for l in tr: n = max(1, round(l.length / 18)); wire.append([[p.x, y(p.x, p.y), p.y] for p in (l.interpolate(k / n, normalized=True) for k in range(n + 1))])
    for i, l in enumerate(tr):
        if l.length < 60: continue
        for s in np.arange(14, l.length - 8, 36.):
            a, b = l.interpolate(s), l.interpolate(s + 1); o = [q.interpolate(q.project(a)) for j, q in enumerate(tr) if j != i]; o = [q for q in o if 2.6 < q.distance(a) < 7]
            if not o: continue
            q = min(o, key=lambda q: q.distance(a)); m = ((a.x + q.x) / 2, (a.y + q.y) / 2)
            if exact.inside(*m) or near_x.query(m)[0] < 15 or any(math.hypot(m[0] - v[0], m[1] - v[2]) < 24 for v in masts): continue
            masts.append([m[0], y(*m), m[1], head(np.array([b.x - a.x, b.y - a.y])), a.distance(q) / 2]); put(*m)
    TL = [LineString(r) for r in st['osm']['rails']]
    for m in exact.MASTS:
        P = Point(m[:2]); d = sorted((l.distance(P), i) for i, l in enumerate(TL))[:2]; masts.append([m[0], y(*m[:2]), m[1], math.pi / 2, max(1.4, (d[0][0] + d[1][0]) / 2), 0 if len(m) < 3 else m[2] if m[2] < 3 else 3 if min(exact.CORNERS, key=lambda c: abs(c[0] - m[0]))[0] < m[0] else 4]); put(*m[:2])
    prov['light rail'] = f'{len(masts)} poles (between the tracks as in street video, 36 m apart by default), wires over the osm tracks'
    # ---- small things: 0 hydrant 1 bin 2 bench 3 bicycle stand 4 stop sign 5 post box 6 bus shelter 7 planter 8 cabinet 9 bus stop pole 10 street name post
    def things(k, v, kind, r=.5, d=2.5, cond=lambda t: True):
        n = 0
        for e in tag(k, v):
            if not cond(e['tags']): continue
            x, z = geo.spot(e); q = settle(x, z, .25, r, d) if inside(x, z, 2) else None
            if not q: continue
            s = street(*q); hd = float(e['tags']['direction']) * math.pi / 180 if str(e['tags'].get('direction', '')).replace('.', '').isdigit() else head(-s[4]) if s and s[2] < 12 else 0.; put(*q); small.append([q[0], y(*q), q[1], hd, kind]); n += 1
        return n
    prov['benches'] = f"{things('amenity', 'bench', 2)} osm"; prov['bins'] = f"{things('amenity', 'waste_basket', 1, .4)} osm"; prov['bicycle stands'] = f"{things('amenity', 'bicycle_parking', 3, 1.)} osm"; prov['post boxes'] = f"{things('amenity', 'post_box', 5, .5)} osm"; prov['planters'] = f"{things('man_made', 'planter', 7, .6)} osm"
    n = 0
    for e in tag('highway', 'bus_stop'):
        x, z = geo.spot(e)
        if not inside(x, z, 3): continue
        shelter = e['tags'].get('shelter') == 'yes' or any(math.dist((x, z), geo.spot(g)) < 9 for g in tag('amenity', 'shelter')); s = street(x, z)
        if not s: continue
        c = s[5] + s[4] * (s[0]['w'] / 2 + (2.4 if shelter else .8)) if s[2] < 6 else np.array([x, z]); q = settle(c[0], c[1], .9 if shelter else .3, 2.4 if shelter else .5, 5)
        if q: put(*q); small.append([q[0], y(*q), q[1], head(-s[4]), 6 if shelter else 9]); n += 1
    prov['bus stops'] = f'{n} osm (with a shelter where tagged)'
    # street names at crossings without signals
    n = 0
    for k in KS:
        if k in st['signal'] or not inside(*pos[k], 8): continue
        l = [(e, q) for e, q in adj[k] if e['m']['t'] != 'alley' and e['m']['n']]; nm = list(dict.fromkeys(e['m']['n'] for e, q in l))
        if len(nm) < 2 or names.get('st:' + nm[0], -1) < 0 or names.get('st:' + nm[1], -1) < 0: continue
        e, q = l[0]; p = e['p'][::-1] if q else e['p']; L = LineString(p); o = next(o for o, _ in l if o['m']['n'] == nm[1]); s = min(o['w'] / 2 + 1., L.length / 2); a, b = L.interpolate(s), L.interpolate(min(s + 2, L.length)); t = np.array([b.x - a.x, b.y - a.y]); t /= np.hypot(*t) or 1; c = np.array([a.x, a.y]) + np.array([-t[1], t[0]]) * (e['w'] / 2 + 1.); c = settle(c[0], c[1], .3, .5, 3)
        if c: put(*c); small.append([c[0], y(*c), c[1], head(np.array([-t[1], t[0]])), 10, names['st:' + nm[0]], names['st:' + nm[1]]]); n += 1
    prov['street name posts'] = f'{n} (names osm, post at one corner by convention)'
    # ---- trees
    cx, cz, ch, cr = crowns(st, say); CK = cKDTree(np.stack([cx, cz], 1)); taken = np.zeros(len(cx), bool); n0 = nh = 0; TS = [e for e in tag('natural', 'tree') if e['type'] == 'node']
    def tree(x, z, h_, r_, t, needle, hue=None):
        a, nd = tone(x, z, r_); a = a if hue is None else a * .55 + hue * .45; nd = needle if needle is not None else nd and h_ > 5 and h_ / (2 * r_) > 1.15
        if nd and needle is None and x < -1050 and by_kerb.contains(Point(x, z)): nd = False     # downtown the street trees are broadleaved (films); only a survey may say otherwise
        if nd: sh = 2
        else: sh = 1 if h_ / (2 * r_) > 1.75 else 0
        trees.append([x, y(x, z), z, sh, h_, r_, a, rng.random() * 6.283]); put(x, z)
    for e in TS:
        x, z = geo.spot(e); t = e['tags']
        if not (F['x0'] + 3 < x < F['x1'] - 3 and F['z0'] + 3 < z < F['z1'] - 3): continue
        d, i = CK.query((x, z)); sp = t.get('species') or t.get('genus') or ''; nl = t.get('leaf_type') == 'needleleaved' or sp.startswith(NEEDLE); bl_ = t.get('leaf_type') == 'broadleaved' or bool(sp) and not nl; hue = .82 if sp.startswith(RED) else .52 if sp.startswith(GOLD) else None
        if d < max(2.2, cr[i] * .8) and not taken[i]: taken[i] = True; H_, r_ = ch[i], cr[i]; nh += 1
        else:
            j0, i0 = int((z - F['z0']) * 2), int((x - F['x0']) * 2); w = h[max(0, j0 - 3):j0 + 4, max(0, i0 - 3):i0 + 4]; H_ = float(w.max()) if w.size else 0
            if H_ < 2.2 or H_ > 30: H_, r_ = 3.6, 1.2                                    # a young one the lidar does not show
            else: r_ = max(1.1, .24 * H_)
        if in_road.contains(Point(x, z)) or any(live[j].distance(Point(x, z)) < .25 for j in T.query(Point(x, z).buffer(.3))) or any(p.contains(Point(x, z)) for p in (lotp[j] for j in LT.query(Point(x, z)))) or any(al[j].contains(Point(x, z)) for j in alt.query(Point(x, z))):
            q = settle(x, z, .4, .5, 2.5)
            if not q: continue
            x, z = q
        if near(x, z, .45) or any(clear[j].contains(Point(x, z)) for j in CT.query(Point(x, z))): continue
        tree(x, z, H_, r_, t, True if nl else False if bl_ else None, hue); n0 += 1
    # recorded statues, cranes, flags: the lidar saw them as something tall, not a tree; nothing grows inside the temple's scaffold
    p = Y.R.ROOT + '/public/city/dressing.json'; tall = [q for r in json.load(open(p, encoding='utf8')) if r['kind'] in ('statue', 'sculpture', 'crane', 'flag', 'fountain') for q in r['p']] if os.path.exists(p) else []; TK = cKDTree(np.array(tall)) if tall else None; nt = 0
    scaffold = [box(-1877, -712, -1864, -672.7), box(-1831, -712, -1817.5, -672.7)]; m = len(trees); trees[:] = [t for t in trees if not any(s.contains(Point(t[0], t[2])) for s in scaffold)]; nt += m - len(trees)
    n1 = 0; sure = len(trees); OK = cKDTree(np.array([[t[0], t[2]] for t in trees]))
    for i in np.nonzero(~taken)[0]:
        x, z = cx[i], cz[i]
        if OK.query((x, z))[0] < max(2., cr[i] * .75) or not (F['x0'] + 3 < x < F['x1'] - 3 and F['z0'] + 3 < z < F['z1'] - 3): continue
        if TK is not None and TK.query((x, z))[0] < 3.5 or any(s.contains(Point(x, z)) for s in scaffold): nt += 1; continue
        if not free(x, z, .4, .8):
            q = settle(x, z, .4, .8, min(3., cr[i]))
            if not q: continue
            x, z = q
        tree(x, z, ch[i], cr[i], {}, None); n1 += 1
    say('trees that are statues, cranes, flags or inside a scaffold', nt); import thin; trees[:] = thin.clean(trees, st['B'], [i < sure for i in range(len(trees))], say)   # (the surveyed ones come first and all stay)
    q = treewalls.clean([list(t) + [i < sure] for i, t in enumerate(trees)], st['B'], [i < sure for i in range(len(trees))], say); q = thin.wires(q, st['B'], [t[8] for t in q], say); trees[:] = thin.edges([t[:8] for t in q], st['B'], [t[8] for t in q], say)
    nx = len(trees); trees[:] = [t for t in trees if not any(math.dist((t[0], t[2]), q) < 1.5 for q in exact.NOT_TREES)]; fx = 0
    for a, b, h_, r_, *to in exact.TREE_FIX:
        for t in trees:
            if math.dist((t[0], t[2]), (a, b)) < 1.5:
                t[4], t[5] = h_, r_; fx += 1
                if to: t[0], t[2] = to; t[1] = y(*to); t[3] = 1 if h_ > 3.5 * r_ else 0
                break
    for a, b, h_, r_ in exact.TREE_ADD: tree(a, b, h_, r_, {}, False)
    say('listed places: signs, poles and roofs taken for trees', nx - len(trees), 'of', len(exact.NOT_TREES), 'heights put right', fx, 'of', len(exact.TREE_FIX))
    prov['trees'] = f'{n0} surveyed in osm ({nh} with height and crown from the lidar), {n1} from the lidar alone'
    ns = 0                                                                            # trees wrapped in strings of lights, as the video shows them: + 10 white, + 20 blue
    for t in trees:
        if t[0] > -1290 or t[4] < 3: continue
        s = street(t[0], t[2])
        if s and s[2] < 5.5 and s[0]['m']['n'] in ('Main Street', '200 South'): t[7] += 20 if rng.random() < .15 else 10; ns += 1
    prov['string lights'] = f'{ns} trees on Main Street and 200 South (street video)'
    # ---- lights of the places and of shop fronts
    col = dict(garage=(.1, 1, .25), fuel=(.75, .95, 1), hide=(.15, .35, 1), paint=(1, .12, .55), impound=(1, .72, .2))
    for p in st['pois']:
        if p['kind'] in col: c = col[p['kind']]; light.append(dict(k='poi', x=p['x'], y=y(p['x'], p['z']) + 4.2, z=p['z'], r=c[0], g=c[1], b=c[2], i=1.4 if p['kind'] != 'hide' else .6, reach=17 if p['kind'] != 'impound' else 24))
    for x, z, nx, nz in st['fronts']: light.append(dict(k='shop', x=x + nx * 1.6, y=y(x + nx * 1.6, z + nz * 1.6) + 3., z=z + nz * 1.6, r=WARM[0], g=WARM[1], b=WARM[2], i=.34, reach=10))
    p = Y.R.ROOT + '/public/city/dressing.json'                                           # what observers recorded in the streets replaces ours near by
    if os.path.exists(p):
        rec = [q for r in json.load(open(p, encoding='utf8')) for q in r.get('p', [])]; n = len(small)
        if rec: K_ = cKDTree(np.array(rec)); small = [s for s in small if s[4] not in (7, 8) or K_.query((s[0], s[2]))[0] > 6]; say('planters and cabinets given up for recorded ones', n - len(small))
    for k_, l_ in ((0, exact.HYDRANTS), (1, exact.BINS)):
        for x, z in l_:
            q = settle(x, z, .3, .6, 3.)
            if q and not any(s[4] == k_ and math.hypot(s[0] - x, s[2] - z) < 12 for s in small): put(*q); small.append([q[0], y(*q), q[1], 0., k_])
    for x, z in exact.YOUNG:
        if free(x, z, .4, .6): tree(x, z, 4., 1.2, {}, False)
    sl = [i for i, l in enumerate(light) if l['k'] == 'street']                             # a lamp of the survey in the way into a garage steps aside along the kerb, with its light
    for l in st['lots']:
        if l['kind'] == 'canopy': continue
        f_, t_, n_ = (np.array(l[k], float) for k in ('front', 't', 'n'))
        for i, q in enumerate(lamps):
            v = np.array([q[0], q[2]]) - f_; a, b = v @ t_, -(v @ n_)
            if abs(a) < 4.5 and -1 < b < l.get('back', WALK) + 4:
                d = t_ * ((6. if a >= 0 else -6.) - a); q[0] += d[0]; q[2] += d[1]; q[1] = y(q[0], q[2]); light[sl[i]]['x'] += d[0]; light[sl[i]]['z'] += d[1]; say('lamp out of the way into', l['kind'], [round(float(c), 1) for c in (q[0], q[2])])
    own = [(-1029.7, 528., 2.4), (-1016.5, 615., 2.4), (-1046., 522., 2.4)]                # the ball, the wire sculpture and the sign wall of the police building are in its model
    n = len(small) + len(trees); clear_ = lambda x, z: not any(math.hypot(x - a, z - b) < r for a, b, r in own) and not any(a < x < c and b < z < d for a, b, c, d in exact.KEEP_OUT); off = {i for i, l in enumerate(lamps) if not clear_(l[0], l[2])}; sl = [i for i, l in enumerate(light) if l['k'] == 'street']; light[:] = [l for i, l in enumerate(light) if i not in {sl[k] for k in off}]; lamps[:] = [l for i, l in enumerate(lamps) if i not in off]; say('lamps in the way', len(off)); trees[:] = [t for t in trees if clear_(t[0], t[2])]; keep_ = []
    for s in small:                                                                       # two things of the survey in one place (a bench on a bench, a bin in a bench): the first stays
        if clear_(s[0], s[2]) and not any(math.hypot(s[0] - o[0], s[2] - o[2]) < 1.2 for o in keep_): keep_.append(s)
    small = keep_; say('things in the way of a model or of each other', n - len(small) - len(trees))
    import barriers; st['barriers'] = barriers.run(st, say) + [[7, 1.] + [round(v, 2) for p in l for v in p] for l in exact.flex()] + [[8, 1.3] + [round(v, 2) for v in c] for c in exact.CABINETS] + [[5] + [round(v, 2) for v in c] for c in exact.SHRUBS]; prov['fences and walls'] = barriers.NOTE[0]
    st['furn'] = dict(lamps=lamps, signals=sig, trees=trees, poles=poles, small=small, wire=wire, masts=masts)
    st['posts'] = [[l[0], l[2], .13] for l in lamps] + [[s[0], s[2], .17] for s in sig] + [[t[0], t[2], min(.32, .05 + .012 * t[4])] for t in trees if t[4] > 3.4] + [[p[0], p[2], .17] for r in poles for p in r]
    st['lamps'] = [{k: (v if isinstance(v, str) else round(float(v), 3)) for k, v in l.items()} for l in light]
    P_ = np.array([[p[0], p[1]] for p in st['posts']]); K = cKDTree(P_); n = len(st['pois']); st['pois'] = [p for p in st['pois'] if p['kind'] != 'stop' or K.query((p['x'], p['z']))[0] > 2.1]; say('stops beside a tree or mast left out', n - len(st['pois']))
    W = []
    def wall(l, x0, x1, d0, d1): c, t, n = np.array(l['front']), np.array(l['t']), np.array(l['n']); W.append(Y.rect(c, t, n, x0, x1, d0, d1))
    for l in st['lots']:
        w, d, k = l['w'] / 2, l['d'], l['kind']
        if k in ('garage', 'paint'): wall(l, -w, -w + .6, 2, d); wall(l, w - .6, w, 2, d); wall(l, -w, w, d - .6, d); wall(l, -w, -w + 2.6, 2, 2.6); wall(l, w - 2.6, w, 2, 2.6)
        if k == 'canopy':
            for x in pumps(l): [wall(l, x - .5, x + .5, d * a - 2.0, d * a + 2.0) for a in rows_of(l)]
        if k == 'deck':
            wall(l, -w, w, d - .4, d); wall(l, -w, -w + .4, 1, d); wall(l, w - .4, w, 1, d)
            for x in (-w + .4, -4.6, 4.6, w - .4):
                for y0 in (1, 8.8, 16.4): wall(l, x - .35, x + .35, y0, y0 + .7)
        if k == 'wash': wall(l, -4.2, -3.6, 3, 19); wall(l, 3.6, 4.2, 3, 19)
        if k == 'impound': wall(l, -w, -5, .2, .5); wall(l, 5, w, .2, .5); wall(l, -w, -w + .3, .2, d); wall(l, w - .3, w, .2, d); wall(l, -w, w, d - .3, d)
    x0, z0, x1, z1 = B['x0'], B['z0'], B['x1'], B['z1']; W += [box(x0 - 8, z0 - 8, x0, z1 + 8), box(x1, z0 - 8, x1 + 8, z1 + 8), box(x0 - 8, z0 - 8, x1 + 8, z0), box(x0 - 8, z1, x1 + 8, z1 + 8)]; st['solid'] = W

def rows_of(l): return (.27, .73) if l['d'] > 13 else (.5,)
def pumps(l):
    """Pump islands across a canopy: an even number, the middle stays free (positions are not in the data: evenly spaced)."""
    n = 1 if l['w'] < 11 else 2 if l['w'] < 24 else 4; return [(-.5 + (i + .5) / n) * l['w'] for i in range(n)]

"""Car parks and street edges: what stands and is painted there -> public/city/lots.bin.gz (drawn by src/city/lots.ts), and the lot lamps' light into lamps.json.
/d/rally/geo/.venv python -X utf8 tools/city/lots.py      (rerun after every bake: it reads the bake's state.pkl and the baked lamps.json; same input, same output)

From data: the car parks, aisles, drives, shops, ticket machines, accessible bays, bus stops (osm), the bays and the direction of their rows (scene.bays: the
lines seen in the NAIP photo), how full a car park is and which bays are taken (NAIP), the trees (lidar), kerbs and parking lanes (streets.py).
By rule, seeded by place: islands round the trees and at the ends of rows, lamps every 30 m, trolley corrals, wheel stops, fronts of shops, hydrants, bins, cabinets."""
import sys, os, json, math, gzip, pickle, random, collections, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.prepared import prep
from scipy.spatial import cKDTree
import geo, scene, layout as Y
from area import ROOT
from layout import F, frame
os.chdir(ROOT); t0 = time.time()
def say(*a): print(f'[{time.time() - t0:5.1f}]', *a, flush=True)
# ---- the kinds, the same numbers as in src/city/lots.ts
CAR, ROW = 1, 2
LAMP, CORRAL, CARTROW, CART, STOPS, BOLLARD, BIN, ICE, PROPANE, PALLET, PUMPKIN, BENCH, RACK, NEWS, VEND, PLANTER, MAT, ABOARD, ACCSIGN, HYDRANT, PAY, CABINET, MAIL, GRATE, CONE, DUMPSTER, FLOWERS, WHEELIE = range(10, 38)
ISLAND = 40
LINES, BLUE, HATCH, ARROW, STOPBAR, FIRE, ZEBRA, KERBRED = range(50, 58)
SEAL, PATCH, MANHOLE, DRAIN = range(61, 65)
TREE = 70
PAINTS = 14                                                                    # how many car colours lots.ts knows; the first are the common ones
B0 = geo.C + 'state.pkl'; st = pickle.load(open(B0, 'rb')); say('state read')
CACHE = geo.C + 'lots_bays.pkl'
if os.path.exists(CACHE) and os.path.getmtime(CACHE) > os.path.getmtime(B0): cells = pickle.load(open(CACHE, 'rb'))
else: scene.bays(st, say); cells = st['bay_cells']; pickle.dump(cells, open(CACHE, 'wb'))
say(len(cells), 'bays painted by the bake')

out = []                                                                       # kind, x, z, angle, a, b, c   (angle: local x runs along (cos, sin); a and b in cm or numbers)
stat = collections.Counter()
def item(k, x, z, w=0., a=0, b=0, c=0): out.append((k, float(x), float(z), float(w) % math.tau, int(round(a)), int(round(b)), int(c))); stat[k] += 1
def R(x, z, s=0): return random.Random(int(round(x * 100)) * 73856093 ^ int(round(z * 100)) * 19349663 ^ s * 83492791)
def ang(u): return math.atan2(u[1], u[0])
def looks(w): return np.array([math.sin(w), -math.cos(w)])                     # where a thing turned by w faces (its local -z)

# ------------------------------------------------------------------ the ground that is free
road = st['roadway']; live = st['live']; LT = STRtree(live); U = st['U']; city = json.load(open('public/city/city.json', encoding='utf8')); BD = city['bounds']
in_map = lambda x, z, m=5: BD['x0'] + m < x < BD['x1'] - m and BD['z0'] + m < z < BD['z1'] - m
CELLS0 = [c for c in cells if in_map(c.centroid.x, c.centroid.y, 4)]
aisles = st['service']; ways = [l.buffer(w / 2 + .1, cap_style='flat') for l, w, t in aisles]; WT = STRtree(ways); walks = [l.buffer(w / 2) for l, w in st['walks']]; KT = STRtree(walks)
STOPS_ = [(p['x'], p['z'], 7. if p['kind'] == 'stop' else max(7., min(p['r'], 13))) for p in city['pois']] + [(1590., 509.5, 9.)] + [(s['x'], s['z'], 7.) for s in city['spawns']]; SP = cKDTree([(a, b) for a, b, _ in STOPS_])
def clear(x, z, r=0.):
    """Away from every stop, garage, hideout, pump and start."""
    return not any(math.hypot(STOPS_[i][0] - x, STOPS_[i][1] - z) < STOPS_[i][2] + r for i in SP.query_ball_point((x, z), 16 + r))
special = unary_union([l['poly'].buffer(3.) for l in st['lots']]); SPL = prep(special)
def solid_near(g): return len(LT.query(g, predicate='intersects')) > 0
RP = prep(road); RB = prep(road.buffer(.12))

# what the city has already: trees, posts, lamps, small things
raw = gzip.open('public/city/treesat.bin.gz', 'rb').read(); q = np.frombuffer(raw, '<u2').reshape(8, -1); q = np.cumsum(q.astype(np.int64), 1) & 65535; sc = json.load(open('public/city/outskirts.json', encoding='utf8')).get('treeScale', 14)
trees = np.stack([q[0] / sc - 2200, q[2] / 28 - 1000, q[3] * .01], 1); TK = cKDTree(trees[:, :2])
SC = json.load(open('public/city/scene.json', encoding='utf8'))['furn']; DR = json.load(open('public/city/dressing.json', encoding='utf8'))
have = [(r[0], r[2]) for k in ('lamps', 'signals', 'small', 'masts', 'ends') for r in SC[k]] + [(p[0], p[1]) for p in st['posts']] + [tuple(p) for r in DR if r['kind'] != 'greens' for p in r['p']]
HK = cKDTree(have); mine = collections.defaultdict(list)
def room(x, z, r):
    """Nothing stands within r of here, neither the city's nor ours."""
    if HK.query((x, z))[0] < r + .25: return False
    i, j = int(x // 4), int(z // 4); return not any(math.hypot(a - x, b - z) < r + q for u in range(i - 1, i + 2) for v in range(j - 1, j + 2) for a, b, q in mine[(u, v)])
def take(x, z, r): mine[(int(x // 4), int(z // 4))].append((x, z, r))

# ------------------------------------------------------------------ rows of bays
class Row:
    """o: the corner at the aisle where it begins; u: along; v: into the bay (n: square to u, the same but for slanted bays)."""
    def __init__(s, o, u, v, per, dep, N, new=False):
        n = np.array([-u[1], u[0]])
        if n @ v < 0: o = o + u * per * N; u = -u; n = -n
        s.o, s.u, s.v, s.n, s.per, s.dep, s.N, s.new = np.asarray(o, float), u, v, n, per, dep, N, new; s.use = [None] * N; s.square = n @ v > .985; s.lot = None
    def at(s, i, d): return s.o + s.u * (i + .5) * s.per + s.v * d
    def cell(s, i): a = s.o + s.u * i * s.per; b = a + s.u * s.per; return Polygon([a, b, b + s.v * s.dep, a + s.v * s.dep])
rows = []; k = 0; G = [np.array(c.exterior.coords)[:4] for c in CELLS0]
while k < len(G):
    a = G[k]; u = a[1] - a[0]; per = np.hypot(*u); u = u / per; v = a[3] - a[0]; dep = np.hypot(*v); v = v / dep; last = 0; j = k + 1
    while j < len(G):
        d = G[j][0] - a[0]; s = d @ u / per; e = abs(d @ np.array([-u[1], u[0]])); q = G[j][1] - G[j][0]
        if e > .25 or abs(np.hypot(*q) - per) > .06 or abs(s - round(s)) > .1 or not 0 < round(s) - last <= 2 or q @ u < .99 * per: break
        last = round(s); j += 1                                                    # (scene.bays keeps every other cell of a row; its lines are all there)
    rows.append(Row(a[0], u, v, per, dep, last + 1)); k = j
say(len(rows), 'rows with', sum(r.N for r in rows), 'bays')
parks = [g for g in Y.geoms(unary_union(st['parking_osm'])) if g.area > 150]; RC = [r.cell(i) for r in rows for i in range(r.N)]; CT = STRtree(RC)

# more rows where a car park has none: the direction of its neighbours or of its longest side, two rows to an aisle
G_ = [q for k in ('grass', 'plants', 'turf', 'water') for q in Y.geoms(U[k])]; GT = STRtree(G_)
RL = STRtree([LineString([r.o, r.o + r.u * r.per * r.N]) for r in rows])
def fill(P):
    cut = [live[j].buffer(1.2) for j in LT.query(P)] + [ways[j].buffer(.5) for j in WT.query(P)] + [walks[j].buffer(.4) for j in KT.query(P)] + [RC[j].buffer(.3) for j in CT.query(P)] + [G_[j].buffer(.3) for j in GT.query(P)]
    free = P.buffer(-.6).difference(unary_union(cut)).difference(road.buffer(1.5)).difference(special); aisle_ok = prep(P.buffer(.8).difference(unary_union([live[j] for j in LT.query(P)] + [RC[j] for j in CT.query(P)])))
    new = []
    for g in Y.geoms(free.buffer(-1.2).buffer(1.2)):
        if g.area < 90: continue
        j = RL.nearest(g.centroid)
        if RL.geometries[j].distance(g) < 25: d0 = ang(rows[j].u)
        else: m = np.array(g.minimum_rotated_rectangle.exterior.coords); d0 = ang(max((m[i + 1] - m[i] for i in range(4)), key=lambda q: np.hypot(*q)))
        best = (0, None); pg = prep(g)
        for a in (d0, d0 + math.pi / 2):
            u = np.array([math.cos(a), math.sin(a)]); n = np.array([-u[1], u[0]]); C = np.array(g.exterior.coords); lo, hi = (C @ n).min(), (C @ n).max(); s0, s1 = (C @ u).min(), (C @ u).max()
            if (hi - lo) * (s1 - s0) > 9e4: continue
            for off in np.arange(0, 17.4, 1.45):
                got = []; y = lo - 17.4 + off
                while y < hi:
                    for q, sg in ((y, -1), (y + 6.8, 1)):                                  # the aisle lies from y to y + 6.8, bays on both its sides
                        run = 0; start = None; c = s0 + .3
                        while c < s1 + 2.7:
                            p = u * c + n * q; ok = c + 2.7 <= s1 and pg.contains(Polygon([p, p + u * 2.7, p + u * 2.7 + n * sg * 5.4, p + n * sg * 5.4])) and aisle_ok.contains(Polygon([p, p + u * 2.7, p + u * 2.7 - n * sg * 4.4, p - n * sg * 4.4]))
                            if ok: start = p if start is None else start; run += 1
                            else:
                                if run >= 3: got.append((start, u, n * sg, run))
                                run = 0; start = None
                            c += 2.7
                    y += 17.6
                N = sum(q[3] for q in got)
                if N > best[0]: best = (N, got)
        for o, u, n, N in best[1] or []: new.append(Row(o, u, n, 2.7, 5.4, N, True))
    return new
more = []; MC = geo.C + 'lots_more.pkl'; KEEP = os.path.exists(MC) and os.path.getmtime(MC) > os.path.getmtime(B0) and '--fill' not in sys.argv     # (two minutes' work: kept)
if KEEP: more = pickle.load(open(MC, 'rb'))
for P in () if KEEP else parks:
    x0, z0, x1, z1 = P.bounds
    if x1 < BD['x0'] or x0 > BD['x1'] or z1 < BD['z0'] or z0 > BD['z1'] or P.area < 400: continue
    more += [r for r in fill(P) if all(in_map(*r.at(i, 0)) for i in (0, r.N - 1))]
if not KEEP: pickle.dump(more, open(MC, 'wb'))
say(len(more), 'rows added where there were none,', sum(r.N for r in more), 'bays'); rows += more

# ------------------------------------------------------------------ what kind of place a car park is
SHOPS = ('restaurant', 'fast_food', 'cafe', 'bar', 'pub', 'fuel', 'pharmacy', 'bank', 'ice_cream', 'marketplace', 'cinema')
place = [(geo.spot(e), e['tags']) for e in geo.elements('places') if e.get('tags')]; shops = [(p, t) for p, t in place if (t.get('shop') and t['shop'] not in ('no', 'vacant') or t.get('amenity') in SHOPS) and in_map(*p)]; SK = cKDTree([p for p, _ in shops])
BIG = [b for b in st['B'] if b['t'].get('shop') in ('supermarket', 'department_store', 'doityourself')]
PT = STRtree(parks); A = np.asarray(geo.aerial()).astype(np.float32).mean(-1); S_, T_ = [v.reshape(-1, 1) for v in np.meshgrid(np.linspace(.2, .8, 4), np.linspace(.15, .85, 7))]
def look(c):
    """The photo inside a bay: mean and spread."""
    a = np.array(c.exterior.coords)[:4]; P = a[0] + (a[1] - a[0]) * S_ + (a[3] - a[0]) * T_; i = ((P[:, 0] - F['x0']) * 2).astype(int).clip(0, A.shape[1] - 1); j = ((P[:, 1] - F['z0']) * 2).astype(int).clip(0, A.shape[0] - 1); v = A[j, i]; return float(v.mean()), float(v.std())
class Lot:
    def __init__(s, P): s.P = P; s.rows = []; s.n = 0; s.kind = 'office'; s.green = False
lots = [Lot(P) for P in parks]; stray = Lot(None)
for r in rows:
    c = Point(r.at(r.N // 2, r.dep / 2)); j = PT.query(c.buffer(6), predicate='intersects'); L = lots[min(j, key=lambda j: parks[j].distance(c))] if len(j) else stray; r.lot = L; L.rows.append(r)
def kind_of(g):
    x, z = g.centroid.x, g.centroid.y
    if any(b['g'].distance(g) < 14 for b in BIG): return 'super'
    if any(g.distance(Point(shops[i][0])) < 24 for i in SK.query_ball_point((x, z), 40 + math.sqrt(g.area))): return 'shop'
    return 'campus' if x > 1450 else 'office'
for L in lots + [stray]:
    if not L.rows: continue
    L.n = sum(r.N for r in L.rows); S = [look(r.cell(i)) for r in L.rows for i in range(r.N)]; med = np.median([m for m, s in S]); q = 0
    if L is not stray: L.kind = kind_of(L.P); c = L.P.centroid; L.trees = sum(1 for i in TK.query_ball_point((c.x, c.y), 260) if L.P.contains(Point(trees[i][:2]))); L.green = L.trees > L.P.area / 1400
    for r in L.rows: r.seen = [abs(S[q + i][0] - med) * .9 + S[q + i][1] for i in range(r.N)]; q += r.N
    full = float(np.mean([s > 24 for r in L.rows for s in r.seen])); L.full = {'super': max(.80, full), 'shop': min(.85, max(.52, full)), 'campus': min(.78, max(.2, full)), 'office': min(.68, max(.25, full))}[L.kind]
    if L is not stray and L.P.contains(Point(1590, 509.5)): L.full = .24                # the start of every run: room to drive about
say('car parks', collections.Counter(L.kind for L in lots if L.rows))

# ------------------------------------------------------------------ islands: round the trees that stand there, and at the ends of rows
CI = [(r, i) for r in rows for i in range(r.N)]; CC = [r.cell(i) for r, i in CI]; CT = STRtree(CC)
soil = prep(unary_union([U['grass'], U['plants'], U['turf']]).buffer(.2))
def blocked(c): m = c.centroid; return solid_near(c.buffer(-.1)) or RP.intersects(c) or not clear(m.x, m.y, 1.) or SPL.intersects(c)
for k, ((r, i), c) in enumerate(zip(CI, CC)):                                    # bays that cannot be used; of two that lie over each other the first one stays
    if blocked(c) or soil.intersects(c.buffer(-.7)) or any(j < k and CI[j][0] is not r and CI[j][0].use[CI[j][1]] is None and CC[j].intersection(c).area > 1.6 for j in CT.query(c)): r.use[i] = 'no'
def island(x, z, w, hx, hz, c): item(ISLAND, x, z, w, hx * 100, hz * 100, c); take(x, z, min(hx, hz))
for x, z, h in trees:
    p = Point(x, z)
    if not in_map(x, z) or RP.contains(p) or soil.contains(p): continue
    hit = [CI[j] for j in CT.query(p.buffer(.8), predicate='intersects') if CI[j][0].use[CI[j][1]] in (None, 'tree')]; g = R(x, z)
    if not hit:
        j = PT.query(p, predicate='within')
        if len(j) and lots[j[0]].rows and not solid_near(p.buffer(1.5)) and not len(CT.query(p.buffer(1.), predicate='intersects')): L = lots[j[0]]; r = min(L.rows, key=lambda r: np.hypot(*(r.o - (x, z)))); island(x, z, ang(r.u), 1.05, 1.05, 1 if g.random() < .3 else 0)
        continue
    r, i = min(hit, key=lambda q: q[0].cell(q[1]).centroid.distance(p)); d = (np.array([x, z]) - r.o) @ r.n
    if d > r.dep - 1.7 or not r.square:                                              # at the head of the bays: a diamond between them
        island(x, z, ang(r.u) + math.pi / 4, .85, .85, 0)
        for q, w in hit:
            if abs((np.array([x, z]) - q.at(w, 0)) @ q.u) < 1.55 and q.use[w] is None: q.use[w] = 'tree'
    elif r.use[i] is None: m = r.at(i, r.dep / 2 + .1); island(m[0], m[1], ang(r.u), r.per / 2 - .12, r.dep / 2 - .12, 0 if g.random() < .7 else 2); r.use[i] = 'isle'
newtrees = 0
for L in lots:
    for r in L.rows:
        if r.N < 6 or not r.square: continue
        for i, sd in ((0, -1), (r.N - 1, 1)):
            if r.use[i] is not None: continue
            e = Point(r.at(i, r.dep / 2) + r.u * sd * (r.per + .6)); g = R(*r.at(i, 1.))
            if len(CT.query(e, predicate='intersects')) or L.kind == 'campus' and not L.green and L.n > 250: continue      # the row goes on, or it is one great field of tar
            if solid_near(e.buffer(.8)) or g.random() > (.95 if L.kind == 'super' else .8 if L.green else .5): continue
            m = r.at(i, r.dep / 2 + .12); c = g.choice((0, 0, 0, 2)) if L.green or L.kind == 'super' else g.choice((0, 2, 2)); r.use[i] = 'isle'; island(m[0], m[1], ang(r.u), r.per / 2 - .1, r.dep / 2 - .14, c)
            if TK.query(m)[0] > 6.5 and g.random() < (.8 if L.green or L.kind in ('super', 'shop') else .35) and not solid_near(Point(m).buffer(3.2)): item(TREE, m[0], m[1], g.random() * math.tau, g.choice((0, 0, 1)), g.uniform(4.2, 7.2) * 100, g.randrange(256)); newtrees += 1
say('islands', stat[ISLAND], 'new trees', newtrees)

# ------------------------------------------------------------------ doors: where the fronts of the shops are
def fronts():
    F_ = []; B = [b for b in st['B'] if b['g'].area > 30]; T = STRtree([b['g'] for b in B]); done = []
    for p, t in shops + [((b['g'].centroid.x, b['g'].centroid.y), b['t']) for b in BIG]:
        j = T.query(Point(p).buffer(2.), predicate='intersects')
        if not len(j): continue
        b = B[min(j, key=lambda j: B[j]['g'].distance(Point(p)))]; g = b['g']; c = np.array((g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area)).simplify(.5).exterior.coords); best = None
        for a, e in zip(c[:-1], c[1:]):
            l = math.dist(a, e)
            if l < 3.5: continue
            u = (e - a) / l; o = np.array([-u[1], u[0]]); m = a + u * np.clip((np.array(p) - a) @ u, min(2., l / 2), max(l - 2., l / 2))
            if g.contains(Point(m + o * .5)): o = -o
            f = m + o * 3.5; P = Point(f)
            if solid_near(P.buffer(1.5)) or not in_map(*f): continue
            lot = min((parks[j].distance(P) for j in PT.query(P.buffer(12))), default=99); s = min(l, 14) * .3 + (6 if lot < 8 else 0) + (5 if road.distance(P) < 7 else 2 if road.distance(P) < 14 else 0) - math.dist(m, p) * .12
            if best is None or s > best[0]: best = (s, m, u, o, l, lot)
        if best is None or any(math.dist(best[1], q) < 7 for q in done): continue
        done.append(best[1]); F_.append((t, *best[1:], b))
    return F_
doors = fronts(); DK = cKDTree([d[1] for d in doors]); say(len(doors), 'shop fronts')
SMITHS = [((-487.8, 543.), (0., 1.), (-1., 0.)), ((-397.2, 536.), (0., 1.), (1., 0.))]            # the two doors: the striped places kept clear before them in the photo (exact_data.HATCH)
SM = [np.array(s[0]) for s in SMITHS]; HATCH_AT = [(-496, 529.4, -488.7, 556.2), (-396.3, 529.8, -389, 542)]
def nearest_door(p): return min(DK.query(p)[0], *(np.hypot(*(np.asarray(p) - s)) for s in SM))

# ------------------------------------------------------------------ accessible bays (osm knows 189), then what the other bays hold
dis = [geo.spot(e) for e in geo.elements('places') if (e.get('tags') or {}).get('amenity') == 'parking_space' and ('disabled' in (e['tags'].get('parking_space') or '') or e['tags'].get('disabled') == 'designated')]; known = 0
for p in dis:
    for j in CT.query(Point(p), predicate='intersects'):
        r, i = CI[j]
        if r.use[i] is None: r.use[i] = 'blue'; known += 1; break
for L in lots:
    if L.n < 12 or any(u == 'blue' for r in L.rows for u in r.use): continue
    want = 4 if L.kind == 'campus' and L.n > 120 else max(1, L.n // 25)
    def D(p): return nearest_door(p) if L.kind in ('super', 'shop') else min((live[j].distance(Point(p)) for j in LT.query(Point(p).buffer(60)) if live[j].area > 200), default=99)
    for d, _, r, i in sorted(((D(r.at(i, 2.)), k, r, i) for k, (r, i) in enumerate((r, i) for r in L.rows if r.square for i in range(r.N) if r.use[i] is None)), key=lambda q: q[:2]):
        if want <= 0: break
        if r.use[i] is None and (i == 0 or r.use[i - 1] != 'blue'):
            r.use[i] = 'blue'; want -= 1
            if i + 1 < r.N and r.use[i + 1] is None: r.use[i + 1] = 'hatch'
for r in rows:
    for i, u in enumerate(r.use):
        m = r.at(i, r.dep / 2)
        if u == 'blue':
            item(BLUE, m[0], m[1], ang(r.u), r.per * 100, r.dep * 100); h = r.at(i, r.dep + .25)
            if room(h[0], h[1], .3) and not len(CT.query(Point(h), predicate='intersects')): item(ACCSIGN, h[0], h[1], ang(r.u)); take(h[0], h[1], .2)
        elif u == 'hatch': item(HATCH, m[0], m[1], ang(r.u), r.per * 100, r.dep * 100, 10)
say('accessible bays', stat[BLUE], 'of them in the map', known)

# ---- trolley corrals, one bay each, where people push trolleys
corrals = []
for L in lots:
    if not L.rows or L.kind != 'super' and not (L.kind == 'shop' and L.n > 90): continue
    want = max(1, L.n // (32 if L.kind == 'super' else 60)); g = R(L.P.centroid.x, L.P.centroid.y, 3); C = [(r, i) for r in L.rows if r.square and r.N >= 7 for i in range(3, r.N - 3) if r.use[i] is None]; g.shuffle(C)
    for r, i in C:
        if want <= 0: break
        m = r.at(i, r.dep / 2)
        if r.use[i] is not None or any(np.hypot(*(m - q)) < 21 for q in corrals): continue
        r.use[i] = 'corral'; corrals.append(m); want -= 1; item(CORRAL, m[0], m[1], ang(r.u), r.per / 2 * 100 - 12, r.dep / 2 * 100 - 25)
        for sd in (-.58, .58):
            if g.random() < .85: p = r.at(i, r.dep - .7) + r.u * sd; item(CARTROW, p[0], p[1], ang(r.u), g.randrange(2, 5))
        for _ in range(g.randrange(1, 4)): p = r.at(i, g.uniform(-1.2, .6)) + r.u * g.uniform(-2.2, 2.2); item(CART, p[0], p[1], g.random() * math.tau)
say('corrals', len(corrals))

# ---- cars: the bays the photo shows taken come first, and those near a door
WEIGHT = [.24, .14, .22, .12, .09, .08, .11]; INK = [.22, .20, .15, .14, .07, .06, .05, .04, .02, .02, .01, .01, .005, .005]
def car(x, z, h, g): item(CAR, x, z, h, g.choices(range(7), WEIGHT)[0], g.choices(range(PAINTS), INK)[0])
for L in lots + [stray]:
    if not L.rows: continue
    C = [(r.seen[i] + R(*r.at(i, 1.), 5).uniform(0, 34) + max(0, 40 - nearest_door(r.at(i, 0))) * .7, r, i) for r in L.rows for i in range(r.N) if r.use[i] is None]; C.sort(key=lambda q: -q[0]); n = int(len(C) * L.full)
    for _, r, i in C[:n]:
        g = R(*r.at(i, 1.), 7); m = r.at(i, r.dep / 2 + g.uniform(-.25, .2)) + r.u * g.gauss(0, .09); h = math.atan2(r.v[0], -r.v[1]) + (0 if g.random() < .8 else math.pi) + g.gauss(0, .022); r.use[i] = 'car'
        if clear(m[0], m[1], 2.): car(m[0], m[1], h, g)
    if L.kind == 'super':                                                              # trolleys left between the cars
        for _, r, i in C[n:]:
            g = R(*r.at(i, 1.), 9)
            if g.random() < .16: m = r.at(i, r.dep - .7) + r.u * g.uniform(-.9, .9); item(CART, m[0], m[1], g.random() * math.tau)
say('cars in the bays', stat[CAR])

# ---- the rows themselves (oil in the bays), new lines, wheel stops where the head of a row looks at a walk or a bed
for r in rows:
    g = R(*r.o, 11); item(ROW, r.o[0], r.o[1], ang(r.u), r.N, r.per * 100, min(255, r.dep * 10)); i = 0
    while r.new and i < r.N:
        if r.use[i] == 'no': i += 1; continue
        j = i
        while j < r.N and r.use[j] != 'no': j += 1
        o = r.o + r.u * i * r.per; item(LINES, o[0], o[1], ang(r.u), j - i, r.per * 100, r.dep * 10); i = j
    if r.square and g.random() < (.75 if r.lot.kind in ('super', 'shop') else .38) and not len(CT.query(Point(r.at(r.N // 2, r.dep + 1.)), predicate='intersects')):
        i = 0
        while i < r.N:
            j = i
            while j < r.N and r.use[j] in (None, 'car', 'blue'): j += 1
            if j > i: m = r.at(i, r.dep - .55); item(STOPS, m[0], m[1], ang(r.u), j - i, r.per * 100)
            i = j + 1

# ------------------------------------------------------------------ lamps: on the islands or where four bays meet, some 30 m apart
LK = cKDTree([(l['x'], l['z']) for l in st['lamps'] if l['k'] == 'street']); lamps = []; isl = [(x, z, w) for k, x, z, w, a, b, c in out if k == ISLAND and b > 180]
for L in lots:
    if not L.rows or L.P.area < 900: continue
    cand = [(0 if 'isle' in (r.use[i], r.use[i - 1]) else 1, r.o + r.u * i * r.per + r.n * (r.dep + .02), r) for r in L.rows if r.square for i in range(1, r.N)] + [(-1, np.array([x, z]) + np.array([-math.sin(w), math.cos(w)]) * 1.7, L.rows[0]) for x, z, w in isl if L.P.contains(Point(x, z))]
    g = R(L.P.centroid.x, L.P.centroid.y, 13); g.shuffle(cand); cand.sort(key=lambda q: q[0]); got = []; gap = 27 if L.kind == 'super' else 33
    for _, p, r in cand:
        if any(np.hypot(*(p - q)) < gap for q in got) or LK.query(p)[0] < 17 or not clear(p[0], p[1], 1) or solid_near(Point(p).buffer(1.2)) or TK.query(p)[0] < 2.2 or RB.contains(Point(p)) or not in_map(*p): continue
        got.append(p); lamps.append(p); item(LAMP, p[0], p[1], ang(r.u)); take(p[0], p[1], .5)
say('lot lamps', len(lamps))

# ------------------------------------------------------------------ arrows in the aisles, stop bars where a drive meets the street, seams of tar, lids
PARKS = prep(unary_union(parks).buffer(1))
def along(l, s): p, q = l.interpolate(s), l.interpolate(min(l.length, s + .5)); p0 = l.interpolate(max(0, min(l.length, s + .5) - .5)); u = np.array([q.x - p0.x, q.y - p0.y]); u /= np.hypot(*u) + 1e-9; return np.array([p.x, p.y]), u, np.array([-u[1], u[0]])
for l, w, t in aisles:
    if l.length < 16 or t.get('service') in ('alley', 'driveway'): continue
    m = l.interpolate(.5, normalized=True); g = R(m.x, m.y, 17)
    if t.get('service') == 'parking_aisle' and PARKS.contains(m) and l.length > 26 and g.random() < .55:
        one = t.get('oneway') == 'yes'
        for s in (6.5, l.length - 6.5):
            p, u, n = along(l, s)
            for sg in ((1,) if one else (1, -1)): c = p + n * sg * (0 if one else 1.55); in_map(*c) and item(ARROW, c[0], c[1], ang(u * sg) + math.pi / 2)
    for rev in (0, 1):                                                                # the end at a street
        l2 = LineString(list(l.coords)[::-1]) if rev else l
        if road.distance(Point(l2.coords[-1])) > 2.5 or t.get('oneway') == 'yes' and rev or t.get('service') == 'drive-through' or w < 4.4: continue
        s = l2.length - l2.intersection(road).length - 5.6
        if s < 6: continue
        p, u, n = along(l2, s); c = p + n * w / 4
        if not RP.contains(Point(c)) and in_map(*c): item(STOPBAR, c[0], c[1], ang(u) + math.pi / 2, max(1.6, w / 2 - .3) * 100, 0, int(g.random() < .6))
for L in lots:
    if not L.rows: continue
    x0, z0, x1, z1 = L.P.bounds; g = R(x0, z0, 19); pp = prep(L.P.buffer(-1.)); d = ang(L.rows[0].u); box_ = (x1 - x0) * (z1 - z0)
    for k, per in ((SEAL, 300), (PATCH, 900), (MANHOLE, 4200), (DRAIN, 2600)):
        for _ in range(int(box_ / per + g.random())):
            x, z = g.uniform(x0, x1), g.uniform(z0, z1); p = Point(x, z)
            if not pp.contains(p) or not in_map(x, z) or solid_near(p.buffer(1.)) or soil.contains(p) or not room(x, z, .9): continue
            if k == SEAL: item(k, x, z, d + g.choice((0, 0, math.pi / 2, math.pi / 2, g.random())), g.uniform(5, 17) * 100, 0, g.randrange(256))
            elif k == PATCH: item(k, x, z, d, g.uniform(1.2, 5) * 100, g.uniform(.8, 2.2) * 100, g.randrange(256))
            else: item(k, x, z, d)

# ------------------------------------------------------------------ before the shops
RAD = {BOLLARD: .15, BIN: .35, ICE: .8, PROPANE: .7, PALLET: .7, PUMPKIN: .8, BENCH: .8, RACK: .7, NEWS: .5, VEND: .6, PLANTER: .5, ABOARD: .4, CARTROW: .7, FLOWERS: .8, CABINET: .6, MAIL: .4, PAY: .25, HYDRANT: .3, DUMPSTER: 1.1, WHEELIE: .35}
def ok(x, z, r, lane=True):
    p = Point(x, z).buffer(r)
    return in_map(x, z) and room(x, z, r) and clear(x, z, r) and not solid_near(p) and not RB.intersects(p) and not (lane and len(WT.query(p, predicate='intersects'))) and not any(CI[j][0].use[CI[j][1]] != 'no' for j in CT.query(p, predicate='intersects'))
def stand(k, x, z, w, a=0, b=0, c=0, lane=True):
    if not ok(x, z, RAD[k] * .8, lane): return False
    item(k, x, z, w, a, b, c); take(x, z, RAD[k]); return True
def before(m, u, o, l, what, d=.75, lane=True):
    """Things along a wall from the door outwards on both sides, their backs to it."""
    w = ang(u); s = [1.9, -1.9]; w += 0 if looks(w) @ o > 0 else math.pi
    for n, k in enumerate(what):
        q = n % 2; r = RAD[k]; step = 2 * r + .35
        for _ in range(7):
            p = np.array(m) + u * (s[q] + (r if q == 0 else -r)) + o * (2.1 if k == ABOARD else d); s[q] += step if q == 0 else -step
            if abs(s[q]) > max(l, 6) + 4: break
            g = R(*p)
            if stand(k, p[0], p[1], w + (g.uniform(-.2, .2) if k == ABOARD else 0), g.randrange(2, 5) if k == CARTROW else 0, 0, g.randrange(256), lane): break
def posts(m, u, o, half, d, lane=True):
    for s in np.arange(-half, half + .1, 1.8):
        p = m + u * s + o * d
        if abs(s) > 1.2 and ok(p[0], p[1], .2, lane): item(BOLLARD, p[0], p[1], 0, 0, 0, 1); take(p[0], p[1], .15)
for m, u, o in SMITHS:
    m, u, o = map(np.array, (m, u, o)); L = LineString([m, m - o * 30]).intersection(unary_union([live[j] for j in LT.query(Point(m).buffer(32))])); f = m - o * L.distance(Point(m)); say('Smiths door', f.round(1))
    before(f, u, o, 40, [ICE, PROPANE, PUMPKIN, PUMPKIN, VEND, FLOWERS, VEND, PALLET, BIN, FLOWERS, BENCH, BIN, CARTROW, CARTROW, PUMPKIN, PALLET, NEWS, BENCH, CARTROW, RACK, CARTROW, BIN], .85, False); posts(f, u, o, 15.3, 3.4, False)
    e = f + o * 1.1; item(MAT, e[0], e[1], ang(u), 150, 90); c = f + o * 4.6; z0, z1 = min(((h[1], h[3]) for h in HATCH_AT), key=lambda h: abs(h[0] + h[1] - 2 * m[1]))
    for z in (z0 - 10.2, z1 + 10.2): item(FIRE, c[0], z, ang(-o) + math.pi / 2, 1800)                    # the red line stops at the striped place, which is the way across
for t, m, u, o, l, lot, b in doors:
    if min(np.hypot(*(m - s)) for s in SM) < 60 and b['t'].get('shop') == 'supermarket': continue
    g = R(m[0], m[1], 23); s = t.get('shop') or ''; am = t.get('amenity') or ''; big = b['g'].area > 1200
    if s in ('supermarket', 'department_store', 'doityourself'): W = [ICE, BIN, PUMPKIN, PROPANE, FLOWERS, VEND, CARTROW, BENCH, CARTROW, PALLET, BIN]
    elif s == 'convenience' or am == 'fuel': W = [ICE, PROPANE, BIN, VEND, PALLET, NEWS]
    elif am in ('restaurant', 'fast_food', 'cafe', 'bar', 'pub', 'ice_cream') or s == 'bakery': W = g.sample([PLANTER, PLANTER, ABOARD, BIN, BENCH, PLANTER, RACK], 3)
    elif s in ('florist', 'gift', 'garden_centre'): W = [FLOWERS, PLANTER, ABOARD]
    else: W = g.sample([PLANTER, BIN, ABOARD, BENCH, PLANTER, NEWS, RACK], g.randrange(0, 3))
    before(m, u, o, l, W); e = m + o * .55
    if g.random() < .5 and not RB.contains(Point(e)): item(MAT, e[0], e[1], ang(u), 85, 45)
    if lot > 9: continue
    if big or s == 'convenience' or am in ('fuel', 'pharmacy'): posts(m, u, o, 6.3, 1.75)
    if big and l > 25 and min(np.hypot(*(m - s)) for s in SM) > 60: c = m + o * 3.6; item(FIRE, c[0], c[1], ang(-o) + math.pi / 2, min(l - 4, 40) * 100)
    c = m + o * 6.4
    if big and min(np.hypot(*(m - s)) for s in SM) > 60 and len(WT.query(Point(c), predicate='within')): item(ZEBRA, c[0], c[1], ang(o), 620, 280)
for L in lots:                                                                       # a skip in a corner at the back
    if L.kind not in ('super', 'shop', 'office') or not L.rows or L.P.area < 700: continue
    e = L.P.exterior; g = R(L.P.centroid.x, L.P.centroid.y, 29)
    for _ in range(14):
        p, u, n = along(LineString(e.coords), g.uniform(0, e.length)); n = n if L.P.contains(Point(p + n * 1.5)) else -n; c = p + n * 1.5
        if road.distance(Point(c)) > 14 and nearest_door(c) > 12 and stand(DUMPSTER, c[0], c[1], ang(u) + (0 if looks(ang(u)) @ n > 0 else math.pi), c=g.randrange(256)): break

# ------------------------------------------------------------------ along the kerbs
DT = STRtree([d.buffer(1.) for d in st['drives']]); ZT = STRtree([z[0].buffer(4.) for z in st['zebra']]); bus = cKDTree([(r[0], r[2]) for r in SC['small'] if r[4] in (6, 9)]); hyd = []; svc = [l for l, w, t in aisles]; SV = STRtree(svc)
for e in st['edges']:
    if e['m']['t'] == 'alley' or e['len'] < 40 or not e.get('lay'): continue
    L = e['len']; w = e['w']; a, b = e['trim']; res = e['m']['t'] in ('residential', 'unclassified'); x, z = np.asarray(e['p'])[len(e['p']) // 2]; town = x < -1000; campus = x > 1450; y = e['lay']; Mk = e['marks']; one = y['oneway']; fwd = 1 if y['f'] else -1
    for sg in (1, -1):
        g = R(x, z, 31 + sg); pk = y['park'][sg]; off = w / 2 + .72
        # ---- cars at the kerb: where a parking lane is mapped or painted, and in broad quiet streets; never where the outer traffic lane (game/ai/traffic.ts laneOf) would touch them
        lane = (w * .2 if sg == fwd else w * .14) if one else w * .3 if w >= 14 else w * .22 if w >= 7 else .2
        side = [(o * sg, k) for o, k in Mk if o * sg > 0]; edge, last = max(side, default=(0., 0)); painted = last == 5 and w / 2 - edge > 2.
        can = pk not in ('no', 'no_parking', 'no_stopping') and not y['bike'][sg] and not e.get('trax') and w / 2 - 2.1 - (lane + .98) > .75 and (pk in ('lane', 'yes', 'street_side') or painted or res and w >= 10.4)
        full = (.72 if town else .45 if campus else .5) if pk in ('lane', 'yes', 'street_side') else .34 if res else .42; stat['kerbs with cars'] += bool(can); s = a + 9.
        while can and s < L - b - 9.:
            c, t, n = frame(e, s, sg); p = c + n * (w / 2 - 1.22); q = Point(p).buffer(3.2); s += 6.3
            if g.random() > full or not clear(p[0], p[1], 4.) or not in_map(*p) or len(DT.query(q, predicate='intersects')) or len(ZT.query(q, predicate='intersects')) or bus.query(p)[0] < 14 or not RP.contains(Point(p).buffer(1.)) or any(svc[j].distance(Point(p)) < 5 for j in SV.query(q)): continue
            h = t * (fwd if one else sg); car(p[0], p[1], math.atan2(h[0], -h[1]) + g.gauss(0, .015), g); stat['street cars'] += 1; take(p[0], p[1], 2.2)
        # ---- the strip behind the kerb
        def strip(k, s, d=off, c=0):
            p, t, n = frame(e, s, sg); q = p + n * d; wq = ang(t if looks(ang(t)) @ -n > 0 else -t)        # looks at the street
            return not len(DT.query(Point(q), predicate='intersects')) and not len(ZT.query(Point(q), predicate='intersects')) and stand(k, q[0], q[1], wq, 0, 0, c)
        s = a + g.uniform(8, 40)
        while s < L - b - 6:                                                              # hydrants, with a red kerb where people would park
            c, t, n = frame(e, s, sg)
            if all(math.dist(c, h) > 85 for h in hyd) and strip(HYDRANT, s):
                hyd.append(c)
                for d in (-3.75, -1.25, 1.25, 3.75) if can or town else (): q = c + t * d + n * (w / 2 + .105); item(KERBRED, q[0], q[1], ang(t), 250)
                s += 60
            s += 11
        for k, per, pr in ((BIN, 62, .8 if town else .25 if campus else .12), (CABINET, 170, .55), (NEWS, 210, .6 if town else .08), (MAIL, 330, .3 if campus else .5), (WHEELIE, 26, .16 if res and not (town or campus) else 0), (PLANTER, 48, .22 if town else 0)):
            s = a + g.uniform(5, per)
            while s < L - b - 4:
                if g.random() < pr: strip(k, s, off + (1.1 if k == CABINET else 0), c=g.randrange(256))
                s += per * g.uniform(.7, 1.4)
for (x, z), t in place:                                                              # ticket machines and news boxes where the map has them
    k = {'parking_tickets': PAY, 'newspapers': NEWS}.get(t.get('vending'))
    if not k or not in_map(x, z): continue
    for d in ((0, 0), (.8, 0), (-.8, 0), (0, .8), (0, -.8), (1.4, 1.4), (-1.4, -1.4)):
        if stand(k, x + d[0], z + d[1], R(x, z).choice((0, math.pi / 2)), lane=False): break
CO = prep(unary_union([U['concrete'], U['paving']]))                                 # iron grates round the trees in the pavements of the town
for x, z, h in trees:
    p = Point(x, z)
    if x < -900 and in_map(x, z) and st['sdf'][int(z - F['z0']), int(x - F['x0'])] > -4 and CO.contains(p) and not soil.contains(p) and not RB.intersects(p.buffer(.6)): item(GRATE, x, z, 0, 75, 75)

# ---- the parking deck of Smith's on 500 East: the rows of the aerial photo on top (lots.ts lifts what stands there), about as full as in the user's picture of 24 December; and the shelter that the model brings
out[:] = [r for r in out if not (-551.4 < r[1] < -488.2 and 455.1 < r[2] < 527) and not (r[0] in (CORRAL, ISLAND, CAR, CART, CARTROW, STOPS) and -536 < r[1] < -531.4 and 571 < r[2] < 583)]
for z, vz, full in ((524.1, 1, .45), (506.9, -1, .6), (512.2, 1, .6), (488.9, -1, .55), (494.2, 1, .5), (470.9, -1, .3), (476.2, 1, .4), (458.1, -1, .3)):
    for i in range(19):
        x = -546.4 + 2.65 * (i + .5); g = R(x, z, 25)
        if g.random() < full: car(x + g.gauss(0, .08), z + g.uniform(-.2, .2), (math.pi if vz > 0 else 0.) + (0 if g.random() < .8 else math.pi) + g.gauss(0, .02), g)

for z, vz, full in ((524., 1, .6), (507., -1, .55), (512., 1, .5), (489., -1, .4), (494., 1, .4), (471., -1, .25), (476., 1, .3)):                  # and in the storey below (c = 1: on the ground)
    for i in range(14 if z > 520 else 18):
        x = -545.4 + 2.65 * (i + .5); g = R(x, z, 26)
        if g.random() < full: item(CAR, x + g.gauss(0, .07), z + g.uniform(-.15, .15), (math.pi if vz > 0 else 0.) + (0 if g.random() < .8 else math.pi), g.choices(range(7), WEIGHT)[0], g.choices(range(PAINTS), INK)[0], 1)

# ---- the car park behind The Other Place (500 East): two rows as the aerial photo has them, nearly full as in the user's picture of 24 December
BOX = lambda r: -656 < r[1] < -590 and 82 < r[2] < 104
out[:] = [r for r in out if not (BOX(r) and r[0] in (CAR, ROW, CART, CARTROW, STOPS, LINES, DUMPSTER, ISLAND))]
for o, u, v, n, dep in ((np.array([-592.6, 90.2]), np.array([-1., 0.]), np.array([0., -1.]), 22, 5.4), (np.array([-632.4, 97.]), np.array([1., 0.]), np.array([0., 1.]), 14, 5.2)):
    item(LINES, o[0], o[1], ang(u), n, 260, dep * 10)
    for i in range(n):
        m = o + u * (i + .5) * 2.6 + v * dep * .5; g = R(m[0], m[1], 24)
        if g.random() < .72: car(m[0] + g.gauss(0, .08), m[1] + g.uniform(-.2, .2), math.atan2(v[0], -v[1]) + (0 if g.random() < .8 else math.pi) + g.gauss(0, .02), g)

# ------------------------------------------------------------------ written: columns, sorted by squares so that neighbours lie together
out.sort(key=lambda r: (r[0], int(r[1] // 64), int(r[2] // 64), r[1], r[2])); N = len(out); K, X, Z, W, A_, B_, C_ = map(np.array, zip(*out))
planes = lambda a: np.frombuffer(a.tobytes(), np.uint8).reshape(-1, a.itemsize).T.tobytes()
def places(v): d = np.diff(np.round(v * 100).astype('<i4'), prepend=np.int32(0)).astype('<i4'); return planes(((d << 1) ^ (d >> 31)).astype('<i4'))
half = lambda a: planes(np.clip(a, 0, 65535).astype('<u2'))
blob = np.array([N], '<u4').tobytes() + K.astype(np.uint8).tobytes() + places(X) + places(Z) + half(np.round(W / math.tau * 65535)) + half(A_) + half(B_) + C_.astype(np.uint8).tobytes()
z_ = gzip.compress(blob, 9, mtime=0); open('public/city/lots.bin.gz', 'wb').write(z_)
LJ = [l for l in json.load(open('public/city/lamps.json', encoding='utf8')) if not l.get('lot')]; n0 = len(LJ); H = st['g']
def ground(x, z): u, v = (x - F['x0']) / 2 - .5, (z - F['z0']) / 2 - .5; i, j = int(u), int(v); a, b = u - i, v - j; return float((H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b)
LJ += [dict(k='street', x=round(float(p[0]), 2), y=round(ground(*p) + 8.0, 2), z=round(float(p[1]), 2), r=1., g=.94, b=.88, i=1.05, reach=24., lot=1) for p in lamps]; json.dump(LJ, open('public/city/lamps.json', 'w', encoding='utf8'), separators=(',', ':'))
names = {v: k for k, v in list(globals().items()) if isinstance(v, int) and k.isupper() and 0 < v < 80 and k not in ('PAINTS', 'N')}
say(N, 'things,', len(z_), 'bytes; lamps.json', n0, '+', len(lamps)); print({names.get(k, k): v for k, v in sorted(stat.items(), key=lambda q: -q[1])})

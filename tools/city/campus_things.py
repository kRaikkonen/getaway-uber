"""What people walk on and sit on between the buildings of the campus, from osm: flights of steps (place, number, handrails as tagged; width of the walk
they belong to; height from the ground that is drawn), bicycle stands (kind and number as tagged), benches turned to their walk, tables of the outdoor
seating, map boards. Not known and plain: how a table or a board looks, how many bicycles stand there. Writes street_facts/things_campus.json (dressing.py takes
it along) and turns the benches of public/city/scene.json; the simple stands there give way to these.
/d/rally/geo/.venv python -X utf8 tools/city/campus_things.py"""
import os, sys, json, math, pickle, collections, re, numpy as np
os.chdir('D:/rally/Getaway'); sys.path.insert(0, 'tools/city'); import geo
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union
from shapely import STRtree
from layout import F
AREA = box(1450, -760, 3010, 560); st = pickle.load(open('tools/city/.cache_east/state.pkl', 'rb'))
E = list({(e['type'], e['id']): e for k in ('land', 'street', 'places') for e in geo.elements(k)}.values())
def shape(e):
    if e['type'] == 'node': return Point(geo.spot(e))
    a = geo.area(e)
    if a is not None: return a
    l = geo.line(e); return LineString(l) if len(l) > 1 else None
def tagged(k, *v): return [(e, g) for e in E if e['tags'].get(k) in v and (g := shape(e)) is not None and g.intersects(AREA)]
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']
houses = [q for g in st['live'] for q in polys(g)]; HT = STRtree(houses); HB = [p.exterior for p in houses]; HX = STRtree(HB)
walks = [(l, w) for l, w in st['walks'] if l.intersects(AREA)]; WT = STRtree([l for l, _ in walks]); road = st['roadway']
flat = [q for k in ('concrete', 'paving') for g in polys(st['U'][k]) if g.intersects(AREA) for q in [g]]; FT = STRtree(flat)
gr = np.load('tools/city/.cache_east/ground.npy') if os.path.exists('tools/city/.cache_east/ground.npy') else None
CELL = json.load(open('public/city/city.json', encoding='utf8'))['fields']; print('fields', {k: CELL[k] for k in list(CELL)[:8]})
def height(x, z):
    u, v = (x - F['x0']) / 2, (z - F['z0']) / 2; i, j = int(u), int(v); u -= i; v -= j; return float((gr[j, i] * (1 - u) + gr[j, i + 1] * u) * (1 - v) + (gr[j + 1, i] * (1 - u) + gr[j + 1, i + 1] * u) * v)
inside = lambda g, m=0.: any(houses[i].buffer(m).intersects(g) for i in HT.query(g.buffer(m + .1)))
dem = np.load('tools/city/.cache_east/dem.npy', mmap_mode='r'); photo = np.load('tools/city/.cache_east/delit.npy', mmap_mode='r')
lawn = [g for k in ('grass', 'turf') for g in polys(st['U'][k]) if g.intersects(AREA)]; LT = STRtree(lawn)
def across(g):
    """How far a flight reaches to its left and right: as long as the lidar's ground stays level across and the photo and the drawn ground show no green (steps of .25 m, 6 m at most)."""
    S = []
    for f in (.2, .35, .5, .65, .8):
        a, b, c = (np.array(g.interpolate(min(1, max(0, f + d)), normalized=True).coords[0]) for d in (-.05, .05, 0)); t = (b - a) / (np.hypot(*(b - a)) or 1); S.append((c, np.array([-t[1], t[0]])))
    def ok(c): i, j = int((c[1] - F['z0']) * 2), int((c[0] - F['x0']) * 2); r, G, b = (int(v) for v in photo[i // 2, j // 2][:3]); return float(dem[i, j]), not (G > r * 1.0 and G > b * 1.12) and not inside(Point(c), .15) and not len(LT.query(Point(c), 'intersects'))
    out = []
    for sg in (-1, 1):
        R = []
        for c, nn in S:
            h0, _ = ok(c); w = .5
            for k in range(2, 25):
                h, free = ok(c + nn * sg * k * .25)
                if not free or abs(h - h0) > .16: break
                w = k * .25
            R.append(w)
        out.append(float(np.median(R)))
    return out
rows, said = [], collections.Counter(); r2 = lambda v: round(float(v), 2)
# ---- steps
W = []
for e, g in tagged('highway', 'steps'):
    t = e['tags']
    if g.geom_type != 'LineString': said['steps drawn as an area'] += 1; continue
    if t.get('bridge') == 'yes' or t.get('indoor') == 'yes' or t.get('tunnel') or t.get('level', '0') != '0' or t.get('layer', '0') != '0': said['steps on bridges or inside'] += 1; continue
    if sum(houses[i].intersection(g).length for i in HT.query(g)) > .3 * g.length: said['steps under a building or its model'] += 1; continue
    a, b = np.array(g.coords[0]), np.array(g.coords[-1]); L = g.length; ya, yb = height(*a), height(*b)
    if yb > ya: g = LineString(g.coords[::-1]); ya, yb = yb, ya
    n = int(t['step_count']) if str(t.get('step_count', '')).isdigit() else 0; rise = ya - yb
    if rise < .25 or L < .8: said['steps where the drawn ground is level'] += 1; continue
    if rise / L > .9: said['steps steeper than steps can be'] += 1; continue
    m = max([walks[i][1] for i in WT.query(g.buffer(.5)) if walks[i][0].distance(Point(g.coords[0])) < .4 or walks[i][0].distance(Point(g.coords[-1])) < .4], default=1.6); l, r = across(g); w = min(l + r, 9.)
    if w < max(1.5, min(m, 3.)): w = max(1.5, min(m, 3.)); said['width of the walk'] += 1
    else: q = g.offset_curve((r - l) / -2 if l + r <= 9 else 0) if len(g.coords) == 2 else g; g = q if q.geom_type == 'LineString' and len(q.coords) >= 2 else g; W.append(w)
    if not 2 <= n <= 60 or not .08 < rise / n < .21: n = max(2, round(rise / .15))
    n = max(2, min(n, int(L / .27))); rows.append({'kind': 'steps', 'p': [[r2(x), r2(z)] for x, z in g.coords], 'size': [r2(w), n], **({'form': 'rail'} if t.get('handrail') == 'yes' else {})}); said['flights of steps'] += 1; said['steps in them'] += n
print('measured widths', np.percentile(W, [0, 10, 25, 50, 75, 90, 100]).round(1), len(W))
# ---- which way a thing by a walk faces: heading (degrees, 0 = towards -z ... as `h` of the rows)
def facing(P, near=9.):
    c = [(walks[i][0].distance(P), i) for i in WT.query(P.buffer(near))]
    if not c: return None
    q = nearest_points(walks[min(c)[1]][0], P)[0]; dx, dz = q.x - P.x, q.y - P.y
    if math.hypot(dx, dz) < .35: l = walks[min(c)[1]][0]; s = l.project(P); a, b = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); dx, dz = -(b.y - a.y), b.x - a.x
    return math.degrees(math.atan2(dx, -dz))
def walls_way(P):
    i = HX.query_nearest(P, max_distance=7) if len(HB) else []
    if not len(i): return None
    l = HB[int(i[0])]; s = l.project(P); a, b = l.interpolate(max(0, s - .7)), l.interpolate(min(l.length, s + .7)); return math.degrees(math.atan2(b.y - a.y, b.x - a.x))
R = np.random.default_rng(72)
# ---- bicycle stands: hoops .9 m apart or a wave for five; a third of the places taken
for e, g in tagged('amenity', 'bicycle_parking'):
    t = e['tags']; c = g.centroid; cap = int(t['capacity']) if str(t.get('capacity', '')).isdigit() else 6; wave = t.get('bicycle_parking') in ('wave', 'wall_loops', 'rack')
    if t.get('bicycle_parking') in ('lockers', 'shed', 'building', 'informal') or inside(c) or road.contains(c): said['bicycle parking indoors or in lockers'] += 1; continue
    if g.geom_type == 'Polygon' and g.area > 3:
        q = g.minimum_rotated_rectangle.exterior.coords; u = max(((np.hypot(q[k + 1][0] - q[k][0], q[k + 1][1] - q[k][1]), k) for k in range(2))); k = u[1]; ang, long = math.atan2(q[k + 1][1] - q[k][1], q[k + 1][0] - q[k][0]), u[0] - .6
    else: a = walls_way(c); f = facing(c); ang = math.radians(a if a is not None else f if f is not None else 0.); long = 99.
    k = min(max(1, math.ceil(cap / (5 if wave else 2))), 14); step = 2.3 if wave else .95; k = max(1, min(k, int(long / step) + 1)); ux, uz = math.cos(ang), math.sin(ang)
    P = [Point(c.x + ux * (i - (k - 1) / 2) * step, c.y + uz * (i - (k - 1) / 2) * step) for i in range(k)]; P = [q for q in P if not inside(q, .3) and not road.contains(q)]
    if P: rows.append({'kind': 'cycle_stands', 'p': [[r2(q.x), r2(q.y)] for q in P], 'h': round(math.degrees(ang)), 'form': 'wave' if wave else 'hoop', 'size': [round(.2 + .3 * float(R.random()), 2)]}); said['bicycle stands'] += len(P)
# ---- tables of the outdoor seating: only where osm outlines it, clear of beds and walls
beds = unary_union([g for g in polys(st['U']['plants']) if g.intersects(AREA)]).buffer(.5); posts = STRtree([Point(p[0], p[1]) for p in st['posts']]); have = json.load(open('public/city/dressing.json', encoding='utf8')); have = [Point(p) for r in have if r['kind'] in ('awning_tables',) for p in r['p']]
for e, g in tagged('leisure', 'outdoor_seating'):
    if any(g.buffer(3).contains(p) for p in have): said['seating the observers drew already'] += 1; continue
    q = g.buffer(-1.3).difference(beds); x0, z0, x1, z1 = g.bounds; P = [Point(x + (.8 if j & 1 else 0) + float(R.uniform(-.35, .35)), z + float(R.uniform(-.35, .35))) for j, z in enumerate(np.arange(z0 + 1, z1, 3.4)) for x in np.arange(x0 + 1, x1, 3.6)]
    P = [p for p in P if q.contains(p) and not inside(p, 1.2) and not len(posts.query(p.buffer(1.2), 'intersects'))]; P = [P[i] for i in sorted(R.permutation(len(P))[:18])]
    if P: rows.append({'kind': 'tables', 'p': [[r2(p.x), r2(p.y)] for p in P]}); said['tables'] += len(P)
# ---- boards with a map of the campus, and signposts
for e, g in tagged('tourism', 'information'):
    k = e['tags'].get('information'); c = g.centroid
    if k in ('map', 'board', 'guidepost') and not inside(c, .2) and not road.contains(c): rows.append({'kind': 'map_board', 'p': [[r2(c.x), r2(c.y)]], 'h': round(facing(c) or 0), **({'form': 'post'} if k == 'guidepost' else {})}); said[k] += 1
json.dump(rows, open('tools/city/street_facts/things_campus.json', 'w', encoding='utf8'), separators=(',', ':')); print(dict(said))
# ---- the small things of the bake: benches face their walk, simple stands give way
p = 'public/city/scene.json'; raw = open(p, encoding='utf8').read(); S = json.loads(raw); small = S['furn']['small']; way = {tuple(np.round(geo.spot(e), 0)): float(e['tags']['direction']) for e in E if e['tags'].get('amenity') == 'bench' and str(e['tags'].get('direction', '')).replace('.', '').isdigit() and e['type'] == 'node'}
n = k = 0; out = []
for s in small:
    c = Point(s[0], s[2])
    if not AREA.contains(c): out.append(s); continue
    if s[4] == 3 and any(Point(q).distance(c) < 6 for r in rows if r['kind'] == 'cycle_stands' for q in r['p']): k += 1; continue
    if s[4] == 2 and tuple(np.round([s[0], s[2]], 0)) not in way and (f := facing(c)) is not None: s = [*s[:3], round(math.radians(f), 3), *s[4:]]; n += 1
    out.append(s)
S['furn']['small'] = out; json.dump(S, open(p, 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print('benches turned', n, 'simple stands gone', k, 'file', len(raw), '->', os.path.getsize(p))

# What lies on the ground, from the surveys: walks, service lanes, car parks, lawns, beds, water (OSM), their real colour and what no
# line describes (aerial photo), and the paint on the streets: crossings, stop lines, turn arrows, parking bays.
import dry_water
import numpy as np, math, collections
from scipy import ndimage as ndi
from PIL import Image
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import layout as Y, geo, shape, exact
from layout import F, W1, H1, WALK, KERB, geoms, frame
# forced surface (aux of a yard): 0 as the photo says
PHOTO, CONCRETE, ASPHALT, GRASS, PLANTS, WATER, PAVING, TURF, SAND = range(9)
SURF = {CONCRETE: 5, ASPHALT: 1, GRASS: 4, PLANTS: 3, WATER: 4, PAVING: 5, TURF: 4, SAND: 3}

def num(t, k, d):
    try: return float(str(t.get(k)).replace('m', '').split(';')[0])
    except Exception: return d
def flat_(g): return [q for q in geoms(g.buffer(0)) if q.area > .3]

def vectors(st, say):
    """Surfaces OSM draws, as disjoint layers: later ones lie on earlier ones."""
    st['walks'] = []; S, L = geo.elements('street'), geo.elements('land'); edges = st['edges']; lay = {k: [] for k in ('grass', 'plants', 'turf', 'sand', 'parking', 'service', 'foot', 'plaza', 'water')}; ways = []
    for e in L:
        t = e['tags']; g = geo.area(e) if e['type'] != 'node' else None
        if g is None: continue
        if t.get('landuse') == 'grass' or t.get('leisure') == 'pitch' and t.get('surface') in ('grass', None) and t.get('sport') not in ('tennis', 'basketball', 'pickleball', 'volleyball', 'beachvolleyball'): lay['grass'].append(g)
        elif t.get('landuse') == 'flowerbed' or t.get('man_made') == 'planter' or t.get('leisure') == 'garden' and g.area < 900: lay['plants'].append(g)
        elif t.get('leisure') == 'pitch' and t.get('surface') == 'artificial_turf': lay['turf'].append(g)
        elif t.get('leisure') == 'pitch' and 'volleyball' in t.get('sport', ''): lay['sand'].append(g)
        elif t.get('amenity') == 'parking' and t.get('parking') not in ('underground', 'multi-storey', 'rooftop'): lay['parking'].append(g)
        elif t.get('leisure') == 'swimming_pool' or t.get('natural') == 'water' or t.get('amenity') == 'fountain': lay['plants' if dry_water.dry(t, g) else 'water'].append(g)
    for e in S:
        t = e['tags']; h = t.get('highway')
        if e['type'] == 'relation' or h in ('pedestrian', 'footway') and (t.get('area') == 'yes' or t.get('area:highway')) and e['type'] == 'way':
            g = geo.area(e)
            if g is not None and h in ('pedestrian', 'footway'): lay['plaza'].append((g, t))
            continue
        if e['type'] != 'way': continue
        c = geo.line(e)
        if len(c) < 2 or t.get('tunnel') == 'yes' or str(t.get('layer', '0')).startswith('-') or t.get('indoor') == 'yes': continue
        l = LineString(c)
        if h == 'service' and t.get('layer') != '2':
            w = num(t, 'width', {'driveway': 3.4, 'alley': 4., 'parking_aisle': 6., 'drive-through': 3.2}.get(t.get('service'), 5.2)); w = min(w, 9); ways.append((l, w, t)); lay['service'].append((l.buffer(w / 2, cap_style='flat', join_style='round', quad_segs=2), t))
        elif h in ('footway', 'path', 'cycleway', 'pedestrian', 'corridor') and t.get('footway') != 'crossing' and not t.get('bridge'):
            w = num(t, 'width', {'cycleway': 2.8, 'pedestrian': 4., 'path': 1.6}.get(h, 1.85 if t.get('footway') == 'sidewalk' else 1.6)); st.setdefault('walks', []).append((l, min(w, 9))); lay['foot'].append((l.buffer(min(w, 9) / 2, cap_style='square', join_style='mitre', mitre_limit=1.5), t))
    st['service'] = ways; U = {}; lay['foot'] = [(g, dict(t, surface='concrete') if t.get('surface') == 'asphalt' and g.area < 30 else t) for g, t in lay['foot']]
    U['grass'] = unary_union(lay['grass']); U['plants'] = unary_union(lay['plants']); U['turf'] = unary_union(lay['turf']); U['sand'] = unary_union(lay['sand'] or [Polygon()]); U['water'] = unary_union(lay['water'])
    st['parking_osm'] = lay['parking']; con = lambda t: t.get('surface') in ('concrete', 'concrete:plates', 'paving_stones', 'sett')
    U['parkc'] = Polygon(); U['asphalt'] = unary_union(lay['parking'] + [g for g, t in lay['service'] if not con(t)] + [LineString(e['p']).buffer(2.6, cap_style='flat') for e in edges if e['m']['t'] == 'alley' and e['m'].get('sf') != 'concrete'])
    U['drivec'] = unary_union([g for g, t in lay['service'] if con(t)] + [LineString(e['p']).buffer(2.6, cap_style='flat') for e in edges if e['m']['t'] == 'alley' and e['m'].get('sf') == 'concrete'])
    pav = lambda t: t.get('surface') in ('paving_stones', 'sett', 'bricks', 'brick'); U['concrete'] = unary_union([g for g, t in lay['foot'] if not pav(t) and t.get('surface') != 'asphalt'] + [g for g, t in lay['plaza'] if not pav(t)]); U['paving'] = unary_union([g for g, t in lay['foot'] + lay['plaza'] if pav(t)]); U['asphalt'] = U['asphalt'].union(unary_union([g for g, t in lay['foot'] if t.get('surface') == 'asphalt'] or [Polygon()]))
    if st.get('plats'): U['concrete'] = U['concrete'].union(unary_union(st['plats']))
    say('ground areas m2', {k: round(v.area) for k, v in U.items() if v.area}); return U

ORDER = [('grass', GRASS), ('plants', PLANTS), ('turf', TURF), ('sand', SAND), ('concrete', CONCRETE), ('paving', PAVING), ('drivec', CONCRETE), ('asphalt', ASPHALT), ('water', WATER)]

def maps(st, OUT, say):
    """yard.jpg: the ground's colour without light, cars, trees and roofs; yardmix.jpg: how much of it is lawn, planting/soil, paving."""
    D, cov = [np.asarray(np.load(geo.C + n + '.npy', mmap_mode='r')) for n in ('delit', 'cover')]; hh = np.asarray(shape.heights()[1]).reshape(geo.H5 // 2, 2, geo.W5 // 2, 2).max((1, 3)); M = np.load(geo.C + 'model.npy', mmap_mode='r'); roof = ~np.isnan(np.asarray(M)[::2, ::2]); hide = ndi.binary_dilation((hh > .7) | roof, iterations=1)
    def fill(a, w, sig=(1.2, 3., 8., 24.)):
        out = np.zeros_like(a); done = np.zeros(w.shape, np.float32)
        for s in sig:
            n = ndi.gaussian_filter(w.astype(np.float32), s); v = np.stack([ndi.gaussian_filter(a[..., k] * w, s) for k in range(a.shape[-1])], -1) / np.maximum(n, 1e-4)[..., None]; t = np.clip(n * 6, 0, 1) * (1 - done); out += v * t[..., None]; done += t
        return out / np.maximum(done, 1e-3)[..., None]
    ok = (~hide).astype(np.float32); c = np.where(hide[..., None], 0, D); f = fill(c, ok); c = np.where(hide[..., None], f, D); c = np.stack([ndi.gaussian_filter(c[..., k], .6) for k in range(3)], -1)
    one = np.stack([(cov == k) for k in (2, 3, 1)], -1).astype(np.float32); m = fill(one * ok[..., None], ok, (.8, 2.5, 7., 20.))
    from aerial import srgb
    Image.fromarray((srgb(np.clip(c * 1.5, 0, 1)) * 255 + .5).astype(np.uint8)).save(OUT + 'tex/yard.jpg', quality=82)
    st['cover2'] = m.argmax(-1) * (m.max(-1) > .35) + (m.max(-1) > .35); say('yard maps'); return c, m

def surface(st, U, sdf):
    """What a wheel feels, 1 m."""
    c = st['cover2']; s = np.where(c == 0, 1, np.where(c == 1, 4, np.where(c == 2, 3, 5))).astype(np.uint8)
    for k, v in ORDER:
        if U[k].area: s[Y.raster(geoms(U[k]))] = SURF[v]
    for l in st['lots']: s[Y.raster([l['poly']])] = 1
    s[(sdf < 0) & (sdf > -.4)] = 5; s[sdf >= 0] = 1; return s

# ------------------------------------------------------------------ paint: polygons (points, colour 0 white 1 yellow)
def quad(c, t, n, a, b, d0, d1): return [tuple(c + t * a + n * d0), tuple(c + t * b + n * d0), tuple(c + t * b + n * d1), tuple(c + t * a + n * d1)]
ARROW = dict(through=[[(-.07, -1.9), (.07, -1.9), (.07, .6), (-.07, .6)], [(-.42, .6), (.42, .6), (0, 1.9)]], right=[[(-.07, -1.9), (.07, -1.9), (.07, .55), (-.07, .8)], [(-.07, .8), (.07, .55), (.45, .55), (.45, .8)], [(.45, .2), (.45, 1.15), (1.05, .675)]])
def crossings(st, say):
    road = st['roadway']; out = []; seen = []; stat = collections.Counter(); st['zebra'] = []; edges = [e for e in st['edges'] + st['stubs'] if e['m']['t'] != 'alley']; SL = [LineString(e['p']) for e in edges]; T = STRtree(SL)
    for e in geo.elements('street'):
        t = e['tags']
        if e['type'] != 'way' or t.get('footway') != 'crossing' and t.get('cycleway') != 'crossing': continue
        c = geo.line(e)
        if len(c) < 2: continue
        l = LineString(c).intersection(road)
        for g in ([l] if l.geom_type == 'LineString' else [q for q in getattr(l, 'geoms', []) if q.geom_type == 'LineString']):
            if g.length < 3: continue
            a, b = np.array(g.coords[0]), np.array(g.coords[-1]); L = math.dist(a, b)
            if L < 2: continue
            u = (b - a) / L; n = np.array([-u[1], u[0]]); mk = t.get('crossing:markings'); mk = mk or ('no' if t.get('crossing') in ('unmarked', 'no') else 'lines' if t.get('crossing') in ('marked', 'traffic_signals') else None)
            src = 'osm' if mk else 'default (none)'; mk = mk or 'no'; stat[f'{mk} {src}'] += 1
            # square to the street under it
            m = (a + b) / 2; j = min(T.query(Point(m).buffer(30)), key=lambda j: SL[j].distance(Point(m)), default=None)
            if j is not None:
                s = SL[j].project(Point(m)); f, tt, nn = frame(edges[j], s, 1)
                if abs(np.dot(u, nn)) > .94: hw = edges[j]['w'] / 2; u = nn; n = tt; k = np.dot(m - f, tt); lo, hi = sorted((np.dot(a - f, nn), np.dot(b - f, nn))); a, b, L = f + tt * k + nn * lo, f + tt * k + nn * hi, hi - lo
            st['zebra'].append((LineString([tuple(a), tuple(b)]), mk, t)); sig = any(math.dist(m, v[:2]) < 14 for v in st.get('midcross', []))
            if sig: seen.append(tuple(m)); mk = 'lines' if mk == 'no' and src != 'osm' else mk; st['zebra'][-1] = (st['zebra'][-1][0], mk, t)
            if mk == 'no' or L < 2.5 or exact.inside(*m): continue                    # there the paint is read in the photo (exact.py)
            e0, e1 = .35, L - .35; W = 3.05 / 2
            if mk in ('lines', 'yes', 'dashes', 'transverse_lines', 'surface', 'ladder', 'ladder:skewed'):
                for s in (-1, 1): out.append((quad(a, u, n, e0, e1, s * W - .15, s * W + .15), 0))
            if mk.startswith('ladder') or mk.startswith('zebra'):
                p = .61 if mk != 'zebra:paired' else .45; k = int((e1 - e0) / (2 * p)); o = ((e1 - e0) - (2 * k - 1) * p) / 2 + e0
                for i in range(k):
                    if mk == 'zebra:double':
                        for d0, d1 in ((-W - .1, -.3), (.3, W + .1)): out.append((quad(a, u, n, o + 2 * p * i, o + 2 * p * i + p, d0, d1), 0))
                    else: out.append((quad(a, u, n, o + 2 * p * i, o + 2 * p * i + p, -W, W), 0))
    for x, z, half, tx, tz, one, dr, dl in st.get('midcross', []):                              # a signal between two streets: its crossing, and the lines cars stop at
        c, t = np.array([x, z]), np.array([tx, tz]); n = np.array([-tz, tx]); k = min((s for s in seen if math.dist(s, c) < 14), key=lambda s: math.dist(s, c), default=None); c = c + t * float((np.array(k) - c) @ t) if k is not None else c
        if exact.inside(*c): continue
        if k is None:
            st['zebra'].append((LineString([tuple(c - n * half), tuple(c + n * half)]), 'lines', {})); stat['at a signal between streets (default lines)'] += 1
            for s in (-1, 1): out.append((quad(c, n, t, -half + .35, half - .35, s * 1.525 - .15, s * 1.525 + .15), 0))
        for s in (1, -1):
            if one and s != one: continue
            out.append((quad(c, t * s, n * s, -4.3, -3.7, (dr if s > 0 else dl) + .3 if not one else -half + .5, half - .5), 0))
    say('crossings', dict(stat)); st['fprov_cross'] = {k: int(v) for k, v in stat.items()}; return out

def lanes_of(e, sg):
    """Middles of the lanes in one direction, from the street's middle outwards (they follow the painted lines)."""
    y = e['lay']; n = y['f'] if sg > 0 else y['b']; m0 = e.get('mid', 0.) * sg; M = [(o * sg, k) for o, k in e['marks'] if (o * sg > m0 + .05 or not (y['f'] and y['b']))]
    if not y['f'] or not y['b']:
        bed = e.get('bed'); o = sorted(o * sg for o, k in e['marks'] if k == 4); b = [(bed[1] if sg > 0 else -bed[0]) if bed and sg * (bed[0] + bed[1]) < 0 else -(e['w'] / 2 - .45)] + o; w = (o[0] - b[0]) if o else min(3.7, e['w'] / 2 - .45 - b[0]); b.append(b[-1] + w); return [(p + q) / 2 for p, q in zip(b[:-1], b[1:])], w
    lo = max(0., e['bed'][1] if sg > 0 else -e['bed'][0]) if e.get('bed') else 1.75 if y['c'] else m0; d = sorted(a for a, k in M if k == 4); s = [a for a, k in M if k == 5]; w = (d[0] - lo) if d else (min(s) - lo if s else min(3.6, e['w'] / 2 - lo - .3)); n2 = len(d) + 1; return [lo + w * (i + .5) for i in range(n2)], w

def lines_at(st, say):
    """Stop lines and turn arrows where streets meet signals and stop signs."""
    out = []; Z = [z[0] for z in st['zebra']]; ZT = STRtree(Z) if Z else None; stops = {(id(e), q) for e, q in st.get('stopsigns', [])}; nb = 0; signs = collections.Counter(); import roadmarks
    for e in st['edges'] + st['stubs']:
        if e['m']['t'] == 'alley' or not e['lay'] or e['len'] < 30: continue
        l = LineString(e['p']); L = l.length; y = e['lay']
        for q, k in enumerate((e['a'], e['b'])):
            arrive = y['b'] if q == 0 else y['f']; sg = -1 if q == 0 else 1
            if not arrive or not (k in st['signal'] or (id(e), q) in stops): continue
            s0 = e['trim'][q] + .4; probe = l if ZT is None else l
            for j in ZT.query(l) if ZT is not None else ():
                x = Z[j].intersection(l)
                if x.is_empty: continue
                s = l.project(x.centroid); s = s if q == 0 else L - s
                if s < 45: s0 = max(s0, s + 1.55 + 1.2)
            if s0 > L * .45: continue
            e.setdefault('stop', [None, None])[q] = s0; c, t, n = frame(e, s0 if q == 0 else L - s0, sg); f = t if q else -t      # f: the way of travel, n its right
            if exact.inside(*c): continue
            one = not (y['f'] and y['b']); hw = e['w'] / 2; mids, w = lanes_of(e, sg); d0 = max(mids[0] - w / 2 + .2, -hw + .5) if one or e.get('bed') else 1.9 if y['c'] else e.get('mid', 0.) * sg + .3; d1 = min(hw - .5, mids[-1] + w / 2); d0 = d0 if not y['c'] or e.get('bed') else .2
            out.append((quad(c, -f, n, 0, .6, d0, d1), 0)); nb += 1; tl = y['turn'][1 if q else -1]
            if tl:
                tl = tl.split('|'); lane = [0.] + mids if y['c'] and len(tl) == len(mids) + 1 else mids if len(tl) == len(mids) else None
                if lane: roadmarks.lane_signs(e, q, s0, sg, lane, tl, out, signs)
    st['fprov_arrows'] = dict(signs); say('stop lines', nb, 'signs', dict(signs)); return out

def bays(st, say):
    """Parking bays: along every aisle, on the sides that have the room; spacing, angle and phase from the photo where its lines show."""
    A = np.asarray(geo.aerial()).astype(np.float32).mean(-1); hp = A - ndi.uniform_filter(A, 9); D = np.load(geo.C + 'cover.npy', mmap_mode='r'); out = []; stat = collections.Counter(); P = unary_union(st['parking_osm']); live = STRtree(st['live']); road = st['roadway']; bad = unary_union([l['poly'].buffer(.3) for l in st['lots']]); U = st['U']
    keep = P.union(unary_union([l.buffer(9.) for l, w, t in st['service'] if t.get('service') == 'parking_aisle']).difference(U['grass']).difference(U['concrete'])).difference(road.buffer(.6)).difference(bad)
    smp = lambda x, z: ndi.map_coordinates(hp, [(z - F['z0']) * 2 - .5, (x - F['x0']) * 2 - .5], order=1, mode='nearest'); done = []; from shapely.prepared import prep; room = prep(keep.buffer(.4)); LS = STRtree([l.buffer(w / 2 - .35, cap_style='flat') for l, w, t in st['service']])
    for l, w, t in st['service']:
        if t.get('service') != 'parking_aisle' or l.length < 7: continue
        c = np.asarray(l.simplify(.4).coords)
        for a, b in zip(c[:-1], c[1:]):
            L = math.dist(a, b)
            if L < 6: continue
            u = (b - a) / L; n = np.array([-u[1], u[0]])
            for sd in (1, -1):
                n1 = n * sd; best = None; d = np.arange(.6, 4.8, .4); s = np.arange(0, L, .25)
                for ang in (90, 60, 45, 120, 135):
                    k = 1 / math.tan(math.radians(ang)); X = a[0] + u[0] * (s[:, None] + d * k) + n1[0] * (w / 2 + d); Zz = a[1] + u[1] * (s[:, None] + d * k) + n1[1] * (w / 2 + d); m = np.median(smp(X, Zz), 1); m = m - m.mean()
                    for per in np.arange(2.5, 3.3, .04) / abs(math.sin(math.radians(ang))): z = np.abs(np.sum(m * np.exp(-2j * np.pi * s / per))) / (np.sqrt(np.sum(m * m) * len(m)) + 1e-6); ph = np.angle(np.sum(m * np.exp(-2j * np.pi * s / per))); best = (z, ang, per, ph) if best is None or z > best[0] else best
                z, ang, per, ph = best; seen = z > .42 and L > 14
                if not seen: ang, per, ph = 90, 2.7, 0.
                o = (-ph / (2 * np.pi) * per) % per; k = 1 / math.tan(math.radians(ang)); N = 0; prev = False; dep = 5.2 if ang == 90 else 4.8
                for i in range(int((L - o) / per) + 1):
                    p = a + u * (o + i * per) + n1 * (w / 2 + .1); q = p + (n1 + u * k) * dep; cell = Polygon([tuple(p), tuple(p + u * per), tuple(q + u * per), tuple(q)]); m = LineString([tuple(p), tuple(q)])
                    ok = i < int((L - o) / per) and room.contains(cell) and not any(st['live'][j].intersects(cell) for j in live.query(cell)) and not any(LS.geometries[j].intersection(cell).area > 1. for j in LS.query(cell)) and not any(g.distance(cell.centroid) < 1.5 for g in done[-400:] if g is not None and g.distance(cell.centroid) < 5)
                    if ok or prev: v = (q - p) / math.dist(p, q); nn = np.array([-v[1], v[0]]); out.append((quad(p, v, nn, 0, dep / abs(math.sin(math.radians(ang))) if False else math.dist(p, q), -.05, .05), 0))
                    if ok: done.append(cell); N += 1
                    prev = ok
                stat['bays, lines read in the photo' if seen else 'bays, standard 2.7 m square'] += N
    # round the Trolley station the bays are those of the photo, one by one
    b, c = exact.bays(); from shapely.geometry import box; n0 = len(done); lots = prep(bad); far = lambda p: not exact.inside(*np.mean(np.asarray(p), 0)); out = [q for q in out if far(q[0])] + [q for q in b if not lots.intersects(Polygon(q[0]))]; done = [g for g in done if not exact.inside(g.centroid.x, g.centroid.y)] + c; stat['bays read one by one in the photo (round the Trolley station)'] = len(c)
    say('parking', dict(stat)); st['fprov_bays'] = {k: int(v) for k, v in stat.items()}; st['bay_cells'] = done; return out

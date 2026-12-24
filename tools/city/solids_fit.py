"""What stops a car, fitted to what is drawn: rewrites only the rings and posts of city.bin / city.json, in every folder given.
The bake makes the solids from the ground plans; the models that took the plans' place have arcades, canopies, forecourts and porches of their own.
  1  node tools/city/drawn_sink.mjs &     node tools/shot.mjs http://127.0.0.1:5180/tools/city/drawn.html --timeout 170      what the city draws at a car's height
  2  node --no-warnings --experimental-transform-types tools/city/lanes.ts                                                    where the game's cars drive
  3  D:/rally/geo/.venv/Scripts/python.exe -X utf8 tools/city/solids_fit.py public/city tools/city/.cache_east/ready_525 [--dry]
Always starts from the bake's own solids (kept in .cache/drawn/baked.npz, taken when city.json has no 'fit'): run twice it gives the same bytes.
  - a plan loses the ground where nothing is drawn and a car gets in (opening 1.8 m or more): under the open sky or under a drawn underside. Where only the
    top of a roof is drawn one would stand inside a house: that stays solid.
  - drawn walls, columns, fences, chained posts, shelters, benches... that nothing stopped at become solid, but never in a place's way in; in a lane or on a street's
    middle line for the player's car alone (json own: from ring, to ring, from post, to post): the game's cars drive there."""
import sys, os, json, gzip, time, collections
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
R = 'D:/rally/Getaway/'; D = R + 'tools/city/.cache/drawn/'; OUT = [a.rstrip('/') + '/' for a in sys.argv[1:] if a[0] != '-']; DRY = '--dry' in sys.argv; t0 = time.time(); os.chdir(R)
def say(*a): print(f'[{time.time() - t0:5.1f}]', *a, flush=True)
def geoms(g): return [] if g.is_empty else [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']
Q, HALF = .2, .9                                              # raster, half the narrowest opening
def read(d):
    J = json.load(open(d + 'city.json', encoding='utf8')); b = gzip.open(d + 'city.bin').read(); return J, b
def sec(J, b, n, t): return np.frombuffer(b, t, J['bin'][n][1], J['bin'][n][0])
J, blob = read(OUT[0])
if 'fit' not in J: np.savez(D + 'baked.npz', off=sec(J, blob, 'ringOff', '<u4'), xz=sec(J, blob, 'ringXZ', '<f4'), posts=sec(J, blob, 'posts', '<f4'), houses=J['houses'], low=J['low'])
Z = np.load(D + 'baked.npz'); off, xz, posts, NH, LOW = Z['off'], Z['xz'].reshape(-1, 2).astype(float), Z['posts'].reshape(-1, 3), int(Z['houses']), int(Z['low'])
F, B = J['fields'], J['bounds']; X0, Z0 = F['x0'], F['z0']; W, H = int(F['w1'] / Q), int(F['h1'] / Q); rings = [xz[off[i]:off[i + 1]] for i in range(len(off) - 1)]; say('baked rings', len(rings), 'houses', NH, 'posts', len(posts))
view = box(B['x0'] + 3.2, B['z0'] + 3.2, B['x1'] - 3.2, B['z1'] - 3.2)          # nearer the edge than this no car comes (collision.ts)

# ---- what is drawn, as thin plan pieces
def tris(n): return np.fromfile(D + n, '<f4').reshape(-1, 10)
def pick(t): return t[(t[:, 3] > .42) & (t[:, 2] < 1.3)]                                       # over what a wheel climbs, under the roof of a car
def stamp(t, out, val=True):
    P = t[:, 4:].reshape(-1, 3, 2).astype(float); L = np.max([np.hypot(*(P[:, i] - P[:, j]).T) for i, j in ((0, 1), (1, 2), (2, 0))], 0); n = np.maximum(1, np.ceil(L / (Q * .6))).astype(int)
    for m in np.unique(n):
        q = P[n == m]
        for i in range(m + 1):
            for j in range(m + 1 - i):
                a, b = i / m, j / m; p = q[:, 0] * (1 - a - b) + q[:, 1] * a + q[:, 2] * b; x = ((p[:, 0] - X0) / Q).astype(int); z = ((p[:, 1] - Z0) / Q).astype(int); ok = (x >= 0) & (z >= 0) & (x < W) & (z < H); out[z[ok], x[ok]] = val
    return out
def shapes(t):
    """The pieces as geometry: a wall is a line, anything else its outline. Rounded to 1 cm, each once."""
    P = np.round(t[:, 4:].reshape(-1, 3, 2).astype(float), 2); P = P[np.unique(np.sort(P[:, :, 0] * 1e6 + P[:, :, 1], 1), axis=0, return_index=True)[1]]
    a, b, c = P[:, 0], P[:, 1], P[:, 2]; ar = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / 2; E = np.stack([b - a, c - b, a - c], 1); L = np.hypot(E[..., 0], E[..., 1]); k = L.argmax(1); m = L.max(1); i = np.arange(len(P))
    flat = ar < np.maximum(m, .01) * .02; ok = m > .02; s = P[i, k]; e = P[i, (k + 1) % 3]; g = np.empty(len(P), object); w = flat & ok; g[w] = shapely.linestrings(np.stack([s[w], e[w]], 1)); w = ~flat & ok; g[w] = shapely.polygons(np.concatenate([P[w], P[w][:, :1]], 1)); return g[ok]
walls = np.vstack([pick(tris('tri_houses.f32')), pick(tris('tri_marks.f32'))]); G = shapes(walls); say('wall pieces', len(walls), 'different ones', len(G))
FX = pick(tris('tri_fixed.f32')); drawn = stamp(FX, stamp(walls, np.zeros((H, W), bool)))

# ---- where a car gets to
def fill(rs):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for p in rs: d.polygon([tuple(v) for v in (p - [X0, Z0]) / Q - .5], fill=1)
    return np.asarray(im) > 0
Sh, Sl = fill(rings[:NH]), fill(rings[NH:]); cov = np.fromfile(D + 'cover.u8', np.uint8).reshape(H // 2, W // 2)
g2 = np.cumsum(np.cumsum(sec(J, blob, 'height', '<u2').reshape(F['h2'], F['w2']), 0, dtype=np.uint16), 1, dtype=np.uint16).astype(np.float32) * J['heightScale']      # bake.dxz back
gz, gx = np.gradient(g2, 2.); steep = np.hypot(gx, gz) > .42; say('steep ground m2', int(steep.sum() * 4))
house_in = ndi.binary_erosion(cov == 1, np.ones((3, 3))) | (cov == 3); up = lambda a, k: np.repeat(np.repeat(a, k, 0), k, 1)
shut = up(house_in, 2) & Sh; shut |= up(steep, 10)[:H, :W] & Sh
im = Image.new('L', (W, H)); d_ = ImageDraw.Draw(im)
for e in J['graph']['edges']: d_.line([tuple(v) for v in (np.array(e['p']).reshape(-1, 2) - [X0, Z0]) / Q], fill=1, width=4)
seed = np.asarray(im) > 0; reach = np.zeros((H, W), bool); T, M = 2000, 300
for i0 in range(0, W, T):
    a, b = max(0, i0 - M), min(W, i0 + T + M); own = slice(i0 - a, min(W, i0 + T) - a)
    O = drawn[:, a:b] | Sl[:, a:b] | shut[:, a:b]; c = ndi.distance_transform_edt(~O, sampling=Q) > HALF; l, n = ndi.label(c); k = np.zeros(n + 1, bool); k[np.unique(l[seed[:, a:b] & c])] = 1; k[0] = 0; reach[:, i0:i0 + T] = k[l][:, own]
say('a car gets to m2', int(reach.sum() * Q * Q), 'of it inside baked solids', int((reach & Sh).sum() * Q * Q))

# ---- the ground that has to stay free of anything new
L_ = np.fromfile(D + 'lanes.f32', '<f4').reshape(-1, 2); mid = [LineString(np.array(e['p']).reshape(-1, 2)) for e in J['graph']['edges']]; near = STRtree(mid); KP = [shapely.buffer(shapely.points(L_), 1.35, quad_segs=2)] + [np.array([g.buffer(1.75) for g in mid], object)]
way = []
for p in J['pois']:
    q = Point(p['x'], p['z']); way.append(q.buffer(2.2 if p['kind'] != 'breaker' else .5))
    if p['kind'] not in ('stop', 'breaker'): r = mid[near.nearest(q)]; way.append(LineString([q, r.interpolate(r.project(q))]).buffer(1.6))
    if p['kind'] in ('garage', 'fuel', 'hide', 'paint', 'impound'): way.append(q.buffer(4.))
way += [Point(s['x'], s['z']).buffer(3.2) for s in J['spawns']] + [Point(1590, 509.5).buffer(3.2)]
strip = []                                                     # a start far from any street: the game's cars drive straight across to the nearest one
for q in [Point(s['x'], s['z']) for s in J['spawns']] + [Point(1590, 509.5)]:
    for m, g in zip(J['graph']['edges'], mid):
        if m['t'] != 'alley' and 25 < g.distance(q) < 160 and mid[near.nearest(q)].distance(q) > 25: strip.append(LineString([q, g.interpolate(g.project(q))]).buffer(75, cap_style='flat'))
strip = unary_union(strip); say('strips from far starts to the streets, m2', int(strip.area))
KP = np.concatenate(KP + [np.array(way, object)]); KT = STRtree(KP)
WAY = np.zeros(len(KP), bool); WAY[len(L_) + len(mid):] = 1
def keep(g, ways=False):
    """Ground near g that must stay open for every car; ways: for the player as well (places, their ways in, spawns)."""
    k = KT.query(g, 'intersects'); k = k[WAY[k]] if ways else k; return unary_union(KP[k]) if len(k) else Polygon()

# ---- houses: every plan and the walls drawn round it
plans = np.array([Polygon(p).buffer(0) for p in rings[:NH]], object); PT = STRtree(plans); GT = STRtree(G); px = lambda v, o: ((np.asarray(v) - o) / Q).astype(int)
lone = np.ones(len(G), bool); i, j = PT.query(G, 'dwithin', distance=.6); lone[i] = 0; of = collections.defaultdict(list)
for a, b in zip(i, j): of[b].append(a)
def window(g, m=1.):
    x0, z0, x1, z1 = g.bounds; a, b = px([x0 - m, x1 + m], X0).clip(0, W - 1); c, d = px([z0 - m, z1 + m], Z0).clip(0, H - 1); return slice(c, d + 1), slice(a, b + 1)
def runs(mask, wz, wx, q):
    """Raster cells as a polygon."""
    out = []
    for r in np.flatnonzero(mask.any(1)):
        e = np.flatnonzero(np.diff(np.r_[0, mask[r].astype(np.int8), 0]))
        for s, t in zip(e[::2], e[1::2]): out.append(box(X0 + (wx + s) * q, Z0 + (wz + r) * q, X0 + (wx + t) * q, Z0 + (wz + r + 1) * q))
    return unary_union(out).simplify(q * .7) if out else Polygon()
tidy = lambda g, tol=.09: [Polygon(q.exterior) for p in geoms(g.simplify(tol)) for q in geoms(p.buffer(0)) if q.area > .012]
FXG = shapes(FX); FT = STRtree(FXG); new = []; stat = collections.Counter(); gone = grown = 0.
for k, p in enumerate(plans):
    sl = window(p); open_ = (reach[sl] & Sh[sl]).sum() * Q * Q; w = [G[a] for a in of.get(k, [])]; wu = unary_union(shapely.buffer(np.array(w, object), .06, cap_style='square', join_style='mitre')) if w else Polygon(); out = wu.difference(p.buffer(.25)) if w else wu
    if open_ < .5 and out.area < .05: new.append(rings[k]); stat['plans kept as they are'] += 1; continue
    K = Polygon()
    if open_ >= .5:
        dom = p.buffer(2.6, join_style='mitre'); fx = FT.query(dom, 'intersects'); cx = slice(sl[0].start // 2, sl[0].stop // 2 + 1), slice(sl[1].start // 2, sl[1].stop // 2 + 1); I = runs(shut[::2, ::2][cx], cx[0].start, cx[1].start, .4)
        free = dom.difference(wu).difference(I)
        if len(fx): free = free.difference(unary_union(shapely.buffer(FXG[fx], .06)))
        parts = []
        for e in geoms(free.buffer(-HALF)):
            s = window(e, 0); z, x = np.nonzero(reach[s]); st = max(1, len(z) // 4000)
            if len(z) and shapely.contains_xy(e, X0 + (x[::st] + s[1].start + .5) * Q, Z0 + (z[::st] + s[0].start + .5) * Q).any(): parts.append(e)
        if parts: K = unary_union(parts).buffer(HALF, join_style='mitre', mitre_limit=2.).intersection(free)
    g = p.difference(K); add = wu.buffer(0); g = unary_union([g, add]); g = g.buffer(.7, join_style='mitre').buffer(-.7, join_style='mitre').union(g); g = unary_union([Polygon(q.exterior) for q in geoms(g)]) if not g.is_empty else g
    more = g.difference(p); no = keep(more) if not more.is_empty else Polygon()
    if not no.is_empty: g = g.difference(no.difference(p))
    q = [np.asarray(v.exterior.coords)[:-1] for v in tidy(g)]; new += q; gone += p.difference(g).area; grown += g.difference(p).area; stat['plans refitted'] += 1; stat['rings out of them'] += len(q)
say('houses', dict(stat), 'm2 opened', round(gone), 'm2 added', round(grown))
def cluster(g, link):
    """Pieces that touch, joined; gaps of 2 x link closed."""
    return geoms(unary_union(shapely.buffer(g, .06, cap_style='square', join_style='mitre')).buffer(link, join_style='mitre').buffer(-link, join_style='mitre')) if len(g) else []
LEFT = []
own = [[], []]
def put(pieces, name):
    """Outlines that may stand where they stand; small round ones become posts. What is in a lane or on a street's middle line stops the player's car alone."""
    r_, p_ = [], []; m = 0
    def out(g, to):
        for v in tidy(g, .08):
            x0, z0, x1, z1 = v.bounds
            if max(x1 - x0, z1 - z0) < .85 and min(x1 - x0, z1 - z0) > .5 * max(x1 - x0, z1 - z0): to[1].append([(x0 + x1) / 2, (z0 + z1) / 2, max(.08, (x1 - x0 + z1 - z0) / 4)])
            else: to[0].append(np.asarray(v.exterior.coords)[:-1])
    for p in pieces:
        n = unary_union([keep(p), strip.intersection(p)])
        if n.is_empty: out(p, (r_, p_)); continue
        q = p.difference(n); m += 1; w = keep(p, True)
        if q.area < .5 * p.area: q = Polygon(); LEFT.append((name, *p.centroid.coords[0], p.area, p.difference(w).area))
        out(q, (r_, p_)); out(p.difference(q.buffer(.01)).difference(w).buffer(-.02).buffer(.02, join_style='mitre'), own)
    say(name, 'rings', len(r_), 'posts', len(p_), 'in a lane or a way', m); return r_, p_
ST = STRtree(np.array([Polygon(p) for p in new] + [Polygon(p).buffer(0) for p in rings[NH:]], object)); have = lambda g: (lambda i: g.difference(unary_union([ST.geometries[k].buffer(.2) for k in i])) if len(i) else g)(ST.query(g, 'intersects'))
r1, p1 = put([q for v in cluster(G[lone], .7) for q in geoms(have(v).intersection(view)) if q.area > .02], 'walls away from any plan')
# ---- what else is drawn and stands fast
FL = [LineString(np.array(r[2:]).reshape(-1, 2)).buffer(.6) for r in json.load(open(OUT[0] + 'scene.json', encoding='utf8'))['furn']['fences'] if r[0] == 7]; bend = STRtree(FL)      # flexible posts: they do not stop a car
furn = tris('tri_furn.f32'); SM = json.load(open(OUT[0] + 'scene.json', encoding='utf8'))['furn']; kind = np.array([s[4] for s in SM['small']]); f5 = furn[furn[:, 0] == 5]; f5 = f5[np.isin(kind[f5[:, 1].astype(int)], (0, 1, 2, 3, 5, 6, 7, 8))]
lo = tris('tri_loose.f32'); lo = lo[np.isin((lo[:, 1] / 10000).round().astype(int), (0, 8, 12, 14, 15, 16, 17, 18, 19, 20))]
P_ = np.vstack([posts[:, :3], np.array([[p[0], p[2], .17] for r in SM['poles'] for p in r])]); PO = STRtree(shapely.buffer(shapely.points(P_[:, :2]), P_[:, 2] + .3))
ts = shapes(pick(np.vstack([tris('tri_works.f32'), FX, f5, lo]))); ts = ts[shapely.length(ts) > .015]; ts = np.delete(ts, np.unique(np.r_[bend.query(ts, 'intersects')[0], PO.query(ts, 'within')[0]])); say('pieces of other things', len(ts))
tall = walls[walls[:, 3] > 1.45]; tall = STRtree(shapely.points(tall[:, 4:].reshape(-1, 3, 2).mean(1).astype(float)))
knee = [len(tall.query(Polygon(p).buffer(.1), 'intersects')) == 0 for p in r1]; r1l = [p for p, k in zip(r1, knee) if k]; r1h = [p for p, k in zip(r1, knee) if not k]; say('of them low enough to look over', len(r1l))
ST = STRtree(np.array([Polygon(p) for p in new + r1] + [Polygon(p).buffer(0) for p in rings[NH:]], object))
r2, p2 = put([q for v in cluster(ts, .35) for q in geoms(have(v).intersection(view)) if q.area > .02], 'things')
def clear(l): return [q for q in l if keep(Point(q[0], q[1]).buffer(q[2])).is_empty and not strip.contains(Point(q[0], q[1]))]
p3 = clear([[m[0], m[2], .24] for m in SM['masts']]); o3 = [q for q in ([m[0], m[2], .24] for m in SM['masts']) if q not in p3 and keep(Point(q[0], q[1]).buffer(q[2]), True).is_empty]; own[1] += o3; say('masts of the tram wire', len(p3), 'and for the player alone', len(o3), 'of', len(SM['masts']))
# ---- trunks as thick as they are drawn (a sapling bends)
tr = tris('trees.f32'); from scipy.spatial import cKDTree
TH = [m['h'] for m in json.load(open(OUT[0] + 'trees.json'))][:3]; tx = tr[:, 4:6].astype(float); th = tr[:, 3] * np.array(TH)[tr[:, 1].astype(int)]; rad = np.clip((np.array([.0187, .0187, .0145]) * TH)[tr[:, 1].astype(int)] * tr[:, 7], .06, .45); d, i = cKDTree(posts[:, :2]).query(tx); say('trees', len(tx), 'posts', len(posts))
po = posts.astype(np.float64).copy(); po[i[d < .12], 2] = rad[d < .12]
GONE = np.array([[-398.2, 530.25], [-201.8, 656.2], [-196.8, 656.2]])   # trees that are not there: at the corner of Smith's east entrance; before the market's north-west corner (the user's photograph)
seen = np.vstack([tx, np.array([[q[0], q[2]] for q in SM['lamps'] + SM['signals'] + [p for r in SM['poles'] for p in r]])]); no = (cKDTree(seen).query(posts[:, :2])[0] > .3) & (posts[:, 2] < 1); no |= (np.hypot(posts[:, None, 0] - GONE[:, 0], posts[:, None, 1] - GONE[:, 1]) < .5).any(1); po = po[~no]      # a post at which nothing stands any more
miss = np.flatnonzero((d > .3) & (th > 3.4) & (np.hypot(tx[:, None, 0] - GONE[:, 0], tx[:, None, 1] - GONE[:, 1]) > .5).all(1)); p4 = clear([[*tx[k], rad[k]] for k in miss]); say('posts without anything', int(no.sum()), 'trees that got one', len(p4))
allp = np.array([list(p) for p in po] + p1 + p2 + p3 + p4 + own[1], float); area = lambda p: .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); turn = lambda p: p if area(p) > 0 else p[::-1]
hi = new + rings[NH:LOW] + r1h; lw = rings[LOW:] + r1l + r2 + own[0]; RR = [turn(np.round(p, 3)) for p in hi + lw]; OWN = [len(RR) - len(own[0]), len(RR), (len(allp) - len(own[1])) * 3, len(allp) * 3]; say('for the player alone: rings', len(own[0]), 'm', round(sum(np.hypot(*(np.roll(q, -1, 0) - q).T).sum() for q in own[0]) / 2), 'posts', len(own[1])); say('rings', len(rings), '->', len(RR), 'points', len(xz), '->', sum(map(len, RR)), 'posts', len(posts), '->', len(allp))
json.dump([[x if isinstance(x, str) else round(float(x), 2) for x in r] for r in LEFT], open(D + 'left_out.json', 'w'))      # drawn, but in a lane or a way: still passable
if DRY: sys.exit()
SE = dict(ringOff=np.cumsum([0] + [len(p) for p in RR]).astype('<u4'), ringXZ=np.vstack(RR).astype('<f4').ravel(), posts=allp.astype('<f4').ravel())
for d in OUT:
    J, b = read(d); out = b''; s = {}
    for n, (o, c) in J['bin'].items():
        size = {'wear': 2, 'height': 2, 'sdf': 1, 'surf': 1}.get(n); a = SE[n].tobytes() if n in SE else b[o:o + c * size]; out += b'\0' * (-len(out) % 4); s[n] = [len(out), int(SE[n].size) if n in SE else c]; out += a
    J.update(bin=s, houses=len(new), low=len(hi), own=OWN, fit=1); open(d + 'city.bin', 'wb').write(gzip.compress(out, 9, mtime=0)); json.dump(J, open(d + 'city.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); say('written', d)

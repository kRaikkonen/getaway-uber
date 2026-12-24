"""West Temple beside Nordstrom (x -2053..-1989, z -486..-385): the street's true height on both sides of the ramp down to City Creek Center.
The bake smoothed the survey across the open cut in the middle of the street and drew both roadways and pavements up to 1.7 m too low. Here the 2 m field takes the
survey's bare earth again (lidar 0.5 m, middle of each 2 m cell; .15 less on the pavements, whose kerb the game adds itself); across the cut and the planter
north of it the street's surface is thought straight from side to side (that is what covers the tunnel, and what the hole in the street is cut out of).
At the ramp's mouth (z -413.7..-410.3) the street is level across, like the floor of the ramp that begins there: 6 to 10 cm off the survey.
Written: a hollow under the tunnel in city.json, height in city.bin, ground.r16(.gz), and by the same amount the baked heights of lamps, signals, small things, trees and places standing there.
Safe to run again: the untouched field is kept in citycreek_west_ground.npz; after a new bake it takes the new field as the untouched one.
/d/rally/geo/.venv python -X utf8 tools/city/below/citycreek_west_ground.py [--undo]"""
import sys, os, json, gzip, numpy as np
from scipy.ndimage import gaussian_filter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); sys.path.insert(0, 'tools/landmarks'); import evidence as V
DIRS = ['public/city/', 'tools/city/.cache_east/ready_525/']; KEEP = 'tools/city/below/citycreek_west_ground.npz'; UNDO = '--undo' in sys.argv
X0, Z0, X1, Z1 = -2056, -490, -1986, -382; HOLLOW = [-2023., -481., -2010., -411., 19.6]; MOUTH = 21.26                                            # the patch; height of the street where the ramp begins

J = json.load(open(DIRS[0] + 'city.json', encoding='utf8')); F, HS, W = J['fields'], J['heightScale'], J['fields']['w2']; assert J['delta']
raw = gzip.open(DIRS[0] + 'city.bin').read(); assert raw == gzip.open(DIRS[1] + 'city.bin').read(), 'the two folders differ'
def field(b): o, n = J['bin']['height']; return np.cumsum(np.cumsum(np.frombuffer(b[o:o + 2 * n], '<u2').reshape(-1, W).astype(np.int64), 1), 0) & 65535
j0, j1, i0, i1 = (int(v) // 2 for v in (Z0 - F["z0"], Z1 - F["z0"], X0 - F["x0"], X1 - F["x0"])); P = np.s_[j0:j1, i0:i1]
H = field(raw); cur = H[P].copy(); g16 = np.fromfile(DIRS[0] + 'ground.r16', '<u2').reshape(-1, W).copy()
if os.path.exists(KEEP) and np.array_equal(np.load(KEEP)['new'], cur): old, old16 = np.load(KEEP)['old'], np.load(KEEP)['old16']; print('the patch is in already: worked out again from the field before it')
else: old, old16 = cur.copy(), g16[P].copy()

# ---- what the survey says
d = V.grid('dem', X0, Z0, X1, Z1) - V.BASE; n, m = d.shape[0] // 4, d.shape[1] // 4; d = np.median(d.reshape(n, 4, m, 4).transpose(0, 2, 1, 3).reshape(n, m, 16), 2)
x, z = X0 + 1 + 2 * np.arange(m), Z0 + 1 + 2 * np.arange(n); o, c = J['bin']['sdf']; s = np.frombuffer(raw[o:o + c], np.int8).reshape(-1, F['w1']); s = ((np.cumsum(np.cumsum(s.astype(np.int64), 1), 0) + 128) & 255) - 128
s = s[2 * j0:2 * j1, 2 * i0:2 * i1].reshape(n, 2, m, 2).mean((1, 3)); t = d - np.where(s < 0, J['kerb'], 0)
a, b = int(np.argmin(abs(x + 2025))), int(np.argmin(abs(x + 2011))); r = z < -414                                       # the cut (with its walls) and the planter
t[r, a:b + 1] = t[r, a:a + 1] + (t[r, b:b + 1] - t[r, a:a + 1]) * (x[a:b + 1] - x[a]) / (x[b] - x[a])
w0 = int(np.argmin(abs(x + 2039))); t[:, :w0] = t[:, w0:w0 + 1]                                       # the raised lawn west of the pavement stays the model's matter
t = gaussian_filter(t, .55, mode='nearest')                                                          # the survey's own noise (3 cm) must not shake a car
k = (x > -2022) & (x < -2014)
for q, f in ((-413, 1.), (-411, 1.), (-409, .6), (-407, .25)): t[z == q] = np.where(k, t[z == q] * (1 - f) + MOUTH * f, t[z == q])
ease = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
g = ease((z + 487) / 17)[:, None] * ease((-384 - z) / 21)[:, None] * ease((x + 2054) / 15)[None] * ease((-1988 - x) / 11)[None]
if UNDO: g = g * 0
new = np.round((old * HS * (1 - g) + t * g) / HS).astype(np.int64); new = np.where(g > 0, new, old)
new16 = np.where(g > 0, np.round(new * HS * 100), old16).astype('<u2')
move = (new - cur) * HS; print('cells changed against the bake', int((new != old).sum()), 'largest rise', round(float((new - old).max() * HS), 2), 'fall', round(float((old - new).max() * HS), 2), '| now moved by at most', round(float(abs(move).max()), 3))
def lift(px, pz):                                                                                     # what the ground at a place moves by in this run
    u, v = (px - X0) / 2 - .5, (pz - Z0) / 2 - .5; i, j = int(np.floor(u)), int(np.floor(v))
    if i < 0 or j < 0 or i + 1 >= m or j + 1 >= n: return 0.
    fu, fv = u - i, v - j; return float((move[j, i] * (1 - fu) + move[j, i + 1] * fu) * (1 - fv) + (move[j + 1, i] * (1 - fu) + move[j + 1, i + 1] * fu) * fv)

# ---- into both folders
H[P] = new; g16[P] = new16; o, c = J['bin']['height']; body = bytearray(raw); body[o:o + 2 * c] = (np.diff(np.diff(H, axis=0, prepend=0), axis=1, prepend=0) & 65535).astype('<u2').tobytes(); assert np.array_equal(field(bytes(body)), H)
packed, packed16 = gzip.compress(bytes(body), 9, mtime=0), gzip.compress(g16.astype('<u2').tobytes(), 9, mtime=0)
dump = lambda v, f: open(f, 'w', encoding='utf8', newline='\n').write(v)
for D in DIRS:
    open(D + 'city.bin', 'wb').write(packed); open(D + 'ground.r16', 'wb').write(g16.astype('<u2').tobytes()); open(D + 'ground.r16.gz', 'wb').write(packed16); told = []
    def put(name, things):                                                                            # numbers change inside the text, everything else of the file stays as it is
        txt = open(D + name, encoding='utf8', newline='').read(); V0 = json.loads(txt); q = things(V0); told.append(f'{name} {q}')
        if q: ascii_ = '\\u' in txt; sep = (', ', ': ') if '", "' in txt[:4000] or '": ' in txt[:4000] else (',', ':'); dump(json.dumps(V0, ensure_ascii=ascii_, separators=sep), D + name)
    def scene(S):
        q = 0
        for kind, L in S['furn'].items():
            if kind in ('fences', 'trees'): continue
            for e in L:
                for it in (e if isinstance(e[0], list) else [e]):
                    h = lift(it[0], it[2]); q += h != 0; it[1] = round(it[1] + h, 2) if h else it[1]
        return q
    def lamps(L):
        q = 0
        for l in L:                                                                                    # a shop window's light belongs to the house, whose foot stays
            h = 0 if l['k'] == 'shop' else lift(l['x'], l['z']); q += h != 0; l['y'] = round(l['y'] + h, 3) if h else l['y']
        return q
    def city(C):
        q = 0; had = list(C.get('hollows', []))
        for p in C['pois']: h = lift(p['x'], p['z']); q += h != 0; p['y'] = round(p['y'] + h, 2) if h else p['y']
        C['hollows'] = [v for v in C.get('hollows', []) if v[:4] != HOLLOW[:4]] + ([] if UNDO else [HOLLOW]); q += C['hollows'] != had                                  # the coarse land under the city (src/city/far.ts, 3.5 m down) goes below the tunnel's floor
        for p in C['graph']['nodes']: h = lift(p[0], p[2]); q += h != 0; p[1] = round(p[1] + h, 2) if h else p[1]
        return q
    put('scene.json', scene); put('lamps.json', lamps); put('city.json', city)
    b = gzip.decompress(open(D + 'treesat.bin.gz', 'rb').read()); T = (np.cumsum(np.frombuffer(b, '<u2').reshape(8, -1).astype(np.int64), 1) & 65535); tx, tz = T[0] / json.load(open(D + 'outskirts.json', encoding='utf8')).get('treeScale', 1) - 2200, T[2] / 28 - 1000; q = 0
    for k in np.nonzero((tx > X0) & (tx < X1) & (tz > Z0) & (tz < Z1))[0]: h = lift(tx[k], tz[k]); T[1, k] = round(T[1, k] + h * 100); q += h != 0
    if q: open(D + 'treesat.bin.gz', 'wb').write(gzip.compress(np.diff(T, axis=1, prepend=0).astype('<u2').tobytes(), 9, mtime=0))
    print(D, 'moved:', ', '.join(told), 'trees', q)
if UNDO: os.path.exists(KEEP) and os.remove(KEEP)
else: np.savez_compressed(KEEP, old=old, old16=old16, new=new)

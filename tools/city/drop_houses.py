"""Houses that are none, taken out of the baked city in place (public/city and the kept bake):
 - what the lidar shows beyond the edge of its own tiles (z > 925): the last row of cells drawn out to the edge of the map, up to 21 m high, across Chipeta Way, Valdez Drive and others
 - lidar/265 and 272: the George S. Eccles 2002 Legacy Bridge over Mario Capecchi Drive (a model of its own now: landmarks/defs/legacy_bridge.py)
 - lidar/365: the covered walk round the building site at 300 South, gone since the tower stands
buildings.bin loses their walls, roofs and boards; roofs.r16 their height, and skyvis.png is made anew from it. The solid outlines follow with solids_fit.py.
Rerun after a bake.   /d/rally/geo/.venv python -X utf8 tools/city/drop_houses.py"""
import gzip, json, os, pickle, shutil, struct, subprocess, sys
import numpy as np, shapely
os.chdir('D:/rally/Getaway'); sys.path[:0] = ['tools/city', 'tools/landmarks']
import layout as Y, evidence as V
from layout import F, W1, H1, geoms
C = 'tools/city/.cache_east/'; OUT = ('public/city/', C + 'ready_525/'); NAMED = {('lidar', 265), ('lidar', 272), ('lidar', 365)}
st = pickle.load(open(C + 'state.pkl', 'rb')); B, rows = st['B'], st['rows']
def beyond(b):
    x0, z0, x1, z1 = b['g'].bounds
    if b['id'][0] != 'lidar' or z1 < 930: return False
    X, Z = np.meshgrid(np.arange(x0, x1 + .5, .5), np.arange(z0, z1 + .5, .5)); return np.isnan(np.array(V.at('dsm', X, Z))).mean() > .5
drop = {i for i, b in enumerate(B) if b['id'] in NAMED or beyond(b)}; print('houses out', len(drop), [B[i]['id'][1] for i in sorted(drop)]); area = shapely.union_all([B[i]['g'] for i in drop]).buffer(.4); shapely.prepare(area)
def houses(f):
    raw = gzip.open(f).read(); k = struct.unpack('<I', raw[:4])[0]; h = json.loads(raw[4:4 + k]); o = 4 + k; body = []; q = 4 + k; gone = np.zeros(h['rows'], bool); lost = [0, 0, 0]
    def cut(t, n):
        nonlocal o; a = np.frombuffer(raw, t, n, o); o += -(-a.nbytes // 4) * 4; return a
    # the rows whose every wall stands on their plots (the bake's own numbers are not kept)
    o = q; mid, row = [], []
    for s in h['sets']:
        x = [np.cumsum(cut('<i4', s['walls'])) / 100 for _ in range(4)]; u = [cut('<u2', s['walls']) for _ in range(9)]; cut('u1', s['walls']); cut('i1', s['walls'] * 2); N, T = s['verts'], s['tris']; [cut(t, n) for t, n in (('<i4', N), ('<i4', N), ('<u2', N), ('<u2', N), ('u1', N), ('u1', N * 3), ('u1', N), ('<i4', T * 3), ('<f4', s['signs'] * 21))]
        mid.append(np.c_[(x[0] + x[2]) / 2, (x[1] + x[3]) / 2]); row.append(u[6])
    mid, row = np.vstack(mid), np.concatenate(row); on = shapely.contains_xy(area, mid[:, 0], mid[:, 1]); n = np.bincount(row, minlength=h['rows']); gone = (np.bincount(row, on, minlength=h['rows']) > .85 * n) & (n > 0); o = q; print('rows', h['rows'], 'gone', int(gone.sum()))
    for s in h['sets']:
        W, N, T, S = s['walls'], s['verts'], s['tris'], s['signs']; x = [np.cumsum(cut('<i4', W)) for _ in range(4)]; u = [cut('<u2', W) for _ in range(9)]; p = cut('u1', W); n = cut('i1', W * 2).reshape(-1, 2)
        v = [np.cumsum(cut('<i4', N)), np.cumsum(cut('<i4', N)), cut('<u2', N), cut('<u2', N), cut('u1', N), cut('u1', N * 3).reshape(-1, 3), cut('u1', N)]; I = np.cumsum(cut('<i4', T * 3)).reshape(-1, 3); sg = cut('<f4', S * 21).reshape(-1, 21)
        kw = ~gone[u[6]]; kt = ~gone[v[3][I[:, 0]]] if T else np.zeros(0, bool); kv = ~gone[v[3]]; new = np.cumsum(kv) - 1; assert not S or not gone[np.round(sg[:, 7]).astype(int)].any()
        assert (kv[I[kt]]).all(); lost = [a + int((~b).sum()) for a, b in zip(lost, (kw, kt, np.ones(1, bool)))]; cw, ct = np.r_[0, np.cumsum(kw)], np.r_[0, np.cumsum(kt)]
        s['cells'] = [[c[0], c[1], int(cw[c[2]]), int(cw[c[3]]), int(ct[c[4]]), int(ct[c[5]]), c[6], c[7]] for c in s['cells']]; s['cells'] = [c for c in s['cells'] if c[3] > c[2] or c[5] > c[4] or c[7] > c[6]]
        d = lambda a: np.diff(a, prepend=0).astype('<i4').tobytes(); body += [d(a[kw]) for a in x] + [a[kw].tobytes() for a in u] + [p[kw].tobytes(), n[kw].tobytes()]
        body += [d(v[0][kv]), d(v[1][kv])] + [a[kv].tobytes() for a in v[2:]] + [d(new[I[kt]].ravel()), sg.tobytes()]; s.update(walls=int(kw.sum()), verts=int(kv.sum()), tris=int(kt.sum()))
    body.append(cut('<f4', h['rows'] * h['stride']).tobytes()); assert o == len(raw), (o, len(raw)); hb = json.dumps(h, separators=(',', ':')).encode(); hb += b' ' * (-(len(hb) + 4) % 4)
    open(f, 'wb').write(gzip.compress(len(hb).to_bytes(4, 'little') + hb + b''.join(b + b'\0' * (-len(b) % 4) for b in body), 9, mtime=0)); print(f, 'walls, triangles, boards out:', lost)
for d in OUT: houses(d + 'buildings.bin.gz')
# their height in the field of roofs, and the light under the sky
m = Y.raster([p for i in drop for p in geoms(B[i]['g'].buffer(1.5))]); roof = np.load(C + 'roof.npy'); X, Z = Y.grid(1); g = np.load(C + 'ground.npy'); ground = np.round(Y.bil(g, X.ravel(), Z.ravel()).reshape(H1, W1) * 10) / 10; roof[m] = ground[m]; np.save(C + 'roof.npy', roof)
for d in OUT:
    r = np.fromfile(d + 'roofs.r16', '<u2').reshape(H1, W1).copy(); r[m] = np.round(ground[m] * 100).clip(0, 65535).astype('<u2'); r.tofile(d + 'roofs.r16'); open(d + 'roofs.r16.gz', 'wb').write(gzip.compress(b'DXZ2' + np.array([W1, H1], '<u4').tobytes() + Y.dxz(r).astype('<i2').tobytes(), 9, mtime=0))
subprocess.check_call(['D:/code2sg/.venv_ol/Scripts/python.exe', 'tools/city/skyvis.py', C, OUT[0]]); shutil.copyfile(OUT[0] + 'skyvis.png', OUT[1] + 'skyvis.png'); print('roof cells', int(m.sum()))

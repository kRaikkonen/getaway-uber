"""The user's Audi A7L (C8) as a source car like the exported ones: public/cars/A7L {car.json, comps.json, steer.json, mesh.binz}.
python tools/vehicle/a7l.py <Audi_A7L_C8.glb>     Model: "Audi A7 L" by Nieve5677, CC-BY-4.0 (see credits.json).
The file has one mesh a material and no names, so its connected pieces are sorted by where they lie and whether they show from outside."""
import sys, os, json, gzip; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np; from glb_parts import load; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); OUT = os.path.join(ROOT, 'public/cars/A7L'); os.makedirs(OUT, exist_ok=True)
J, P, _ = load(sys.argv[1])
S = 5.076 / 20.769287; XM = 5.6275; HUB = -0.461; R0 = 1.468; Z0 = (6.8075 - 5.546) / 2                 # real length; the wheels' middle; on the ground
car = lambda q: np.stack([-(q[..., 0] - XM), q[..., 1] - (HUB - R0), -(q[..., 2] - Z0)], -1) * S       # nose at -z, +x right
R = R0 * S; PIV = {k: car(np.array(c)) for k, c in dict(FL=(8.999, HUB, 6.818), FR=(2.256, HUB, 6.797), RL=(9.001, HUB, -5.546), RR=(2.254, HUB, -5.546)).items()}
TOE = dict(FL=24.96, FR=25.04, RL=0, RR=0)                                                                   # the file stands with its front wheels turned
MID = {'F': np.mean([PIV['FL'][2], PIV['FR'][2]]), 'R': np.mean([PIV['RL'][2], PIV['RR'][2]])}
# ---- pieces: one list of triangles with their vertices, each with a piece number
V, N, I, M, C = [], [], [], [], []; nv = nc = 0
for m in range(2, 19):                                                                                       # (0 and 1: scraps of another car's tyre, far outside)
    q = [p for p in P if p['mat'] == m]; pos = np.concatenate([p['pos'] for p in q]); nr = np.concatenate([p['nrm'] for p in q]); o = np.cumsum([0] + [len(p['pos']) for p in q]); ix = np.concatenate([p['idx'] + a for p, a in zip(q, o)])
    _, w = np.unique(np.round(pos, 3), axis=0, return_inverse=True); w = w.ravel(); g = coo_matrix((np.ones(2 * len(ix)), (np.r_[w[ix[:, 0]], w[ix[:, 1]]], np.r_[w[ix[:, 1]], w[ix[:, 2]]])), shape=(w.max() + 1,) * 2); n, l = connected_components(g, False)
    V.append(car(pos)); N.append(nr * [-1, 1, -1]); I.append(ix + nv); M.append(np.full(len(ix), m)); C.append(l[w[ix[:, 0]]] + nc); nv += len(pos); nc += n
V, N, I, M, C = map(np.concatenate, (V, N, I, M, C)); T = V[I]; MAT = np.zeros(nc, int); MAT[C] = M; CNT = np.bincount(C, minlength=nc); LO = np.full((nc, 3), 9.0); HI = -LO
for k in range(3): np.minimum.at(LO[:, k], C, T[..., k].min(1)); np.maximum.at(HI[:, k], C, T[..., k].max(1))
# ---- how much of each piece shows from outside with the windows shut: dense points into depth maps from all round
A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; rng = np.random.default_rng(1); k = np.clip(np.ceil(A / 4e-5), 1, 4000).astype(int); W = np.repeat(np.arange(len(T)), k); u, v = rng.random((2, len(W))); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
p = T[W, 0] + (T[W, 1] - T[W, 0]) * u[:, None] + (T[W, 2] - T[W, 0]) * v[:, None]; w = A[W] / k[W]; seen = np.zeros(len(p), bool); H = 0.0085
for e, n in ((0.05, 10), (0.45, 8), (1.0, 4)):
    for a in np.arange(n) * 2 * np.pi / n + e:
        d = np.array([np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)]); x = np.cross(d, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, d); key = ((p @ x + 3) / H).astype(int) * 1000 + ((p @ y + 3) / H).astype(int); z = p @ d; o = np.lexsort((-z, key)); ks = key[o]; first = np.r_[True, ks[1:] != ks[:-1]]; top = np.full(key.max() + 1, -9.0); top[ks[first]] = z[o][first]; seen |= z > top[key] - 0.012
VIS = np.bincount(C[W], w * seen, nc) / np.maximum(np.bincount(C[W], w, nc), 1e-12)
# ---- materials: named so that build.mjs knows what they are
srgb = lambda c: [round(float(x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055), 4) for x in c]; mats, order = {}, []; none = dict(f='', src='', st=[1, 1, 0, 0])
def mat(name, col=(0.02, 0.02, 0.02), metal=0.0, smooth=0.5, paint=False, glass=None):
    if name not in mats:
        mats[name] = len(order); a = glass if glass is not None else 1
        order.append(dict(name='M_A7L_' + name, shader='Universal Render Pipeline/' + ('Complex Lit' if paint else 'Lit'), queue=3000 if glass is not None else 2000, kw='_CLEARCOAT' if paint else '_SURFACE_TYPE_TRANSPARENT' if glass is not None else '',
            p=dict(_BaseMap=none, _BaseColor=[*srgb(col), a], _Smoothness=smooth, _Metallic=metal, _MetallicGlossMap=none, _BumpMap=none, _Surface=1 if glass is not None else 0, _Cull=2, _ClearCoatMask=1 if paint else 0, _ClearCoatSmoothness=0.96)))
    return mats[name]
SEATS = [(1237, .14, .06), (896, .10, -.39), (274, 0, .99), (354, .25, 1.21), (356, .27, .29), (88, .56, 1.03)]
def piece(c):
    """(node, slot) of a piece."""
    m, lo, hi, n, mid = MAT[c], LO[c], HI[c], CNT[c], (LO[c] + HI[c]) / 2; side = 'R' if mid[0] > 0 else 'L'
    # -- wheels: wholly inside the tyre's cylinder about its axle
    if m not in (6, 11, 12, 13) and hi[1] < 0.74 and abs(mid[0]) > 0.6:
        ax = 'F' if mid[2] < 0 else 'R'; key = ax + side; q = T[C == c].reshape(-1, 3) - PIV[key]; t = np.radians(TOE[key]); q = np.stack([q[:, 0] * np.cos(t) + q[:, 2] * np.sin(t) * SPIN, q[:, 1], -q[:, 0] * np.sin(t) * SPIN + q[:, 2] * np.cos(t)], 1); r = np.hypot(q[:, 1], q[:, 2]).max()
        if r < R + 0.004 and abs(q[:, 0]).max() < 0.17:
            if m == 16: return 'Wheel_' + key, mat('Tyre', (0.0095, 0.0095, 0.01), 0, 0.14)
            if m == 14 and n > 3000: return 'Caliper_' + key, mat('Caliper_grey', (0.05, 0.051, 0.053), 0.4, 0.6)
            if m in (3, 14): return 'Wheel_' + key, mat('BrakeRotor_disc', (0.42, 0.42, 0.43), 0.9, 0.62) if r > 0.15 else mat('Hub_dark', (0.03, 0.03, 0.03), 0.3, 0.4)
            if m == 5: return 'Wheel_' + key, mat('Rim_silver', (0.45, 0.455, 0.46), 0.9, 0.78)
            if m == 7: return 'Wheel_' + key, mat('Badge_wheel', (0.62, 0.62, 0.63), 1, 0.85)
            if m == 2: return 'Wheel_' + key, mat('Rim_barrel', (0.035, 0.036, 0.038), 0.6, 0.6) if n == 1700 else mat('Rim_dark', (0.02, 0.0205, 0.021), 0.5, 0.78)
            return 'Wheel_' + key, mat('Hub_dark', (0.03, 0.03, 0.03), 0.3, 0.4)
    if m == 6: return 'Model/body', mat('Paint_body', (0.1, 0.105, 0.11), 0.6, 0.7, paint=True)
    if m == 12: return 'Model/glass', mat('Lens_mirror', (0.6, 0.3, 0.05), 0, 0.98, glass=0.2) if n < 60 else mat('Window_front', (0.01, 0.011, 0.011), 0, 0.98, glass=0.3)
    if m == 13: return ('Model/lamps', mat('TailLamp_third', (0.12, 0.003, 0.002), 0, 0.92)) if n == 519 else ('Model/glass', mat('Window_rear', (0.008, 0.009, 0.009), 0, 0.98, glass=0.6))
    if m == 11: return 'Model/glass', mat('Lens_cover', (0.6, 0.6, 0.6), 0, 0.98, glass=0.05)
    if m == 4: return 'Model/lamps', mat('TailLamp_red', (0.17, 0.004, 0.003), 0, 0.93)
    if m == 9: return 'Model/lamps', mat('TailLamp_led', (0.26, 0.006, 0.004), 0, 0.9)
    if m == 10: return 'Model/lamps', mat('Lamp_drl', (0.72, 0.73, 0.75), 0, 0.8)
    if m == 8: return 'Model/lamps', mat('Lamp_blue', (0.02, 0.09, 0.5), 0.2, 0.8)
    cabin = lo[2] > -1.2 and hi[2] < 2.35 and hi[1] > 0.3 and max(abs(lo[0]), abs(hi[0])) < 0.95 and VIS[c] < 0.55
    if m == 18: return 'Model/interior', mat('Interior_wood', (0.05, 0.037, 0.028), 0, 0.5)
    if m == 17: return 'Model/interior', mat('Interior_alu', (0.34, 0.345, 0.35), 0.8, 0.6)
    if cabin:
        wheel = lo[0] > -0.57 and hi[0] < -0.17 and lo[2] > -0.5 and hi[2] < -0.26 and lo[1] > 0.7 and hi[1] < 1.07
        if m in (5, 7): return 'Model/steering_wheel' if wheel else 'Model/interior', mat('Interior_alu', (0.34, 0.345, 0.35), 0.8, 0.6)
        if wheel: return 'Model/steering_wheel', mat('Interior_wheel_leather' if n > 4000 else 'Interior_wheel_hub', (0.018, 0.018, 0.0185) if n > 4000 else (0.027, 0.027, 0.028), 0, 0.42)
        if any(n == a and abs(min(abs(lo[0]), abs(hi[0])) - x) < 0.03 and abs(lo[2] - z) < 0.03 for a, x, z in SEATS): return 'Model/interior', mat('Interior_leather', (0.031, 0.028, 0.026), 0, 0.45)
        return 'Model/interior', mat('Interior_gloss', (0.012, 0.012, 0.013), 0, 0.85) if m == 2 else mat('Interior_soft', (0.024, 0.0242, 0.025), 0, 0.33)
    lampF = hi[2] < -1.7 and lo[1] > 0.63 and hi[1] < 0.81 and abs(mid[0]) > 0.45; lampR = lo[2] > 2.15 and lo[1] > 0.77 and hi[1] < 0.96
    if m == 7:
        if lampF or lampR: return 'Model/lamps', mat('Lamp_reflector', (0.62, 0.63, 0.65), 0.75, 0.88)
        if hi[1] > 1.05 and lo[0] * hi[0] > 0 and hi[1] - lo[1] < 0.15 and abs(mid[0]) > 0.9: return 'Model/mirrors', mat('Mirror_glass', (0.72, 0.74, 0.76), 1, 0.98)
        if abs(mid[2]) > 2.2 and (hi - lo).max() < 0.16: return 'Model/badges', mat('Badge_chrome', (0.68, 0.69, 0.7), 1, 0.9)
        return 'Model/trim', mat('Chrome_trim', (0.66, 0.67, 0.68), 1, 0.9)
    if m in (5, 3): return 'Model/trim', mat('Chrome_trim', (0.66, 0.67, 0.68), 1, 0.9)
    if lampF: return 'Model/lamps', mat('Lamp_housing', (0.012, 0.012, 0.013), 0.2, 0.75)
    if m in (2, 14): return 'Model/trim', mat('Trim_glossy', (0.007, 0.007, 0.0075), 0, 0.9)
    if VIS[c] < 0.3: return 'Model/floor', mat('Undercarriage', (0.015, 0.015, 0.015), 0, 0.1)
    return 'Model/trim', mat('Trim_black', (0.014, 0.014, 0.0145), 0, 0.5)
# which way the front wheels are turned back: the sign that leaves the tyre narrow
t = np.radians(25); c0 = np.flatnonzero((MAT == 16) & (LO[:, 0] > 0) & (HI[:, 2] < 0))[0]; q = T[C == c0].reshape(-1, 3) - PIV['FR']; SPIN = min((1, -1), key=lambda s: np.ptp(q[:, 0] * np.cos(t) + q[:, 2] * np.sin(t) * s)); print('tyre width', round(float(np.ptp(q[:, 0] * np.cos(t) + q[:, 2] * np.sin(t) * SPIN)), 3), 'radius', round(R, 4))
# panes modelled facing the cabin (the rear screen) are turned to the outside
for c in np.flatnonzero(np.isin(MAT, (11, 12, 13))):
    t_ = np.flatnonzero(C == c); P_ = V[I[t_]]; g = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); m_ = P_.mean(1); out = m_ - np.stack([m_[:, 0] * 0, m_[:, 1] * 0 + 0.6, m_[:, 2] * 0.55], 1); s_ = float((g * out).sum())
    if abs(s_) > 0 and s_ < 0: I[t_] = I[t_][:, [0, 2, 1]]; g = -g; print('pane turned', c, MAT[c], len(t_))
    u_ = np.unique(I[t_]); nn = np.zeros_like(V); [np.add.at(nn, I[t_][:, k], g) for k in range(3)]
    if float((nn[u_] * N[u_]).sum()) < 0: N[u_] = -N[u_]
# the file's normals run round the folds of the panels, which crumples every reflection along a door's edge
from creases import calm, creases
for m_ in (6, 2, 13, 12):
    t_ = np.flatnonzero(M == m_); s_, n_, i_ = creases(V, N, I[t_]); n_ = calm(V[s_], n_, i_) if m_ == 6 else n_; I[t_] = i_ + len(V); V = np.concatenate([V, V[s_]]); N = np.concatenate([N, n_]); print('normals', m_, len(t_), 'triangles', len(s_), 'vertices')
where = [piece(c) for c in range(nc)]; groups = {}
for c, w_ in enumerate(where): groups.setdefault(w_, []).append(c)
blob, off, meshes, rend = [], 0, [], []
def put(a):
    global off; b = a.tobytes(); o = off; blob.append(b); off += len(b); return o
for (path, m), cs in sorted(groups.items(), key=lambda g: (not g[0][0].startswith('Wheel_'), g[0])):
    ix = I[np.isin(C, cs)]; use, ix = np.unique(ix, return_inverse=True); ix = ix.reshape(-1, 3).astype(np.int32); pos, nr, org = V[use], N[use], np.zeros(3)
    if path[:5] in ('Wheel', 'Calip'):
        k = path[-2:]; t = np.radians(TOE[k]) * SPIN; q = pos - PIV[k]; turn = lambda a: np.stack([a[:, 0] * np.cos(t) + a[:, 2] * np.sin(t), a[:, 1], -a[:, 0] * np.sin(t) + a[:, 2] * np.cos(t)], 1); pos, nr = turn(q), turn(nr); org = np.array([0.8242 * np.sign(PIV[k][0]), R, MID[k[0]]])
    o = off; put((pos * [1, 1, -1]).astype('<f4')); put((nr * [1, 1, -1]).astype('<f4')); put(np.zeros((len(pos), 2), '<f4')); s = put(ix[:, [0, 2, 1]].astype('<i4'))
    rend.append(dict(path=path, mesh=len(meshes), mats=[m], m=[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, float(org[0]), float(org[1]), float(-org[2]), 1], en=1, shadow=1)); meshes.append(dict(name=path.split('/')[-1] + '_' + order[m]['name'][6:], off=o, vc=len(pos), n=1, t=0, uv=1, uv1=0, col=0, subs=[[s, ix.size]]))
# liners in the four wheel housings: the file has none, and the street shows through over the tyres
LP, LN, LI = [], [], []
def sheet(rows, nor):
    o = len(LP); w_ = len(rows[0]); LP.extend(p for r_ in rows for p in r_); LN.extend(p for r_ in nor for p in r_)
    for i in range(len(rows) - 1):
        for j in range(w_ - 1):
            a_, b_, c_, d_ = o + i * w_ + j, o + i * w_ + j + 1, o + (i + 1) * w_ + j, o + (i + 1) * w_ + j + 1
            for t_ in ((a_, b_, d_), (a_, d_, c_)):
                q_ = [np.array(LP[k]) for k in t_]; LI.append(t_ if np.cross(q_[1] - q_[0], q_[2] - q_[0]) @ np.array(LN[t_[0]]) > 0 else (t_[0], t_[2], t_[1]))
for k in PIV:
    s_, cz, rr = np.sign(PIV[k][0]), MID[k[0]], R + 0.092; an = np.radians(np.linspace(-22, 202, 29)); ring = lambda r_, x_: [(s_ * x_, R + r_ * np.sin(a_), cz + r_ * np.cos(a_)) for a_ in an]
    sheet([ring(rr, 0.5), ring(rr, 0.7), ring(rr, 0.885)], [[(0, -np.sin(a_), -np.cos(a_)) for a_ in an]] * 3); sheet([ring(0.02, 0.5), ring(rr * 0.6, 0.5), ring(rr, 0.5)], [[(s_, 0, 0)] * len(an)] * 3)
lp, ln, li = np.array(LP), np.array(LN, float), np.array(LI, np.int32); m = mat('Undercarriage', (0.015, 0.015, 0.015), 0, 0.1)[1] if isinstance(mat('Undercarriage'), tuple) else mat('Undercarriage', (0.015, 0.015, 0.015), 0, 0.1)
o = off; put((lp * [1, 1, -1]).astype('<f4')); put((ln * [1, 1, -1]).astype('<f4')); put(np.zeros((len(lp), 2), '<f4')); s = put(li[:, [0, 2, 1]].astype('<i4')); rend.append(dict(path='Model/liners', mesh=len(meshes), mats=[m], m=[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], en=1, shadow=1)); meshes.append(dict(name='liners', off=o, vc=len(lp), n=1, t=0, uv=1, uv1=0, col=0, subs=[[s, li.size]]))
for r in rend: print(r['path'].ljust(22), order[r['mats'][0]]['name'].ljust(30), meshes[r['mesh']]['subs'][0][1] // 3)
json.dump(dict(renderers=rend, meshes=meshes, materials=order), open(OUT + '/car.json', 'w')); json.dump(dict(ids={}, comps={}, tex={}), open(OUT + '/comps.json', 'w'))
with gzip.open(OUT + '/mesh.binz', 'wb', 6) as f: f.write(b''.join(blob))
print('triangles', len(I), 'materials', len(order), 'MB', os.path.getsize(OUT + '/mesh.binz') >> 20, 'wheels', {k: np.round(v, 3).tolist() for k, v in PIV.items()})
# ---- the steering wheel (Unity frame, z forward): centre, axis towards the driver, radius, and the tube's middle all round for the hands
sw = [c for c, w_ in enumerate(where) if w_[0] == 'Model/steering_wheel']; big = max(sw, key=lambda c: CNT[c]); q = np.unique(np.round(T[C == big].reshape(-1, 3) * [1, 1, -1], 4), axis=0); c = (q.min(0) + q.max(0)) / 2; sel = q
for _ in range(12):
    a = np.linalg.svd(sel - sel.mean(0), full_matrices=False)[2][2]; a = -a if a[2] > 0 else a; x = np.cross([0, 1, 0], a); x /= np.linalg.norm(x); y = np.cross(a, x); d = np.c_[(q - c) @ x, (q - c) @ y]; o = (d.min(0) + d.max(0)) / 2; c = c + x * o[0] + y * o[1]; rad = np.hypot(*(d - o).T); r = np.percentile(rad, 99.5); sel = q[rad > .9 * r]; c = c + a * ((sel - c) @ a).mean()
json.dump(dict(centre=c.round(4).tolist(), axis=a.round(4).tolist(), radius=round(float(r), 4), parts=[dict(r=i, s=0, runs=[0, meshes[e['mesh']]['subs'][0][1] // 3]) for i, e in enumerate(rend) if e['path'] == 'Model/steering_wheel']), open(OUT + '/steer.json', 'w')); print('steering wheel', c.round(3), a.round(3), round(float(r), 3))
ix = os.path.join(ROOT, 'public/cars/index.json'); I_ = json.load(open(ix)); I_['cars'] = sorted(set(I_['cars']) | {'A7L'}); json.dump(I_, open(ix, 'w'))

"""The user's BMW M5 (G90) as a source car like the exported ones: public/cars/M5 {car.json, comps.json, mesh.binz, tex}.
python tools/vehicle/m5.py <bmw_g90_m5.glb>     Model: "BMW G90 M5" by JUST GAME, CC-BY-4.0 (see docs/CREDITS.md)."""
import sys, os, json, gzip, io, re; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np; from PIL import Image; from glb_parts import load
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); OUT = os.path.join(ROOT, 'public/cars/M5'); os.makedirs(OUT + '/tex', exist_ok=True)
J, P, image = load(sys.argv[1])
srgb = lambda c: [round(float(x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055), 4) for x in c]
mats, order = {}, []
def mat(name, col=(0.02, 0.02, 0.02), metal=0.0, smooth=0.5, tex=None, paint=False, glass=None):
    if name not in mats:
        f = ''
        if tex is not None: f = f't{tex}.png'; p = OUT + '/tex/' + f; im = Image.open(io.BytesIO(image(tex))).convert('RGB'); im.save(p)
        mats[name] = len(order); a = glass if glass is not None else 1
        order.append(dict(name='M_M5_' + name, shader='Universal Render Pipeline/' + ('Complex Lit' if paint else 'Lit'), queue=3000 if glass is not None else 2000, kw='_CLEARCOAT' if paint else '_SURFACE_TYPE_TRANSPARENT' if glass is not None else '',
            p=dict(_BaseMap=dict(f=f, src='', st=[1, 1, 0, 0]), _BaseColor=[1, 1, 1, 1] if tex is not None else [*srgb(col), a], _Smoothness=smooth, _Metallic=metal, _MetallicGlossMap=dict(f='', src='', st=[1, 1, 0, 0]), _BumpMap=dict(f='', src='', st=[1, 1, 0, 0]), _Surface=1 if glass is not None else 0, _Cull=2, _ClearCoatMask=1 if paint else 0, _ClearCoatSmoothness=0.96)))
    return mats[name]
SKIP = re.compile(r'Engine|Trunk_Interior|Trunk_Grille2|GlassInside|Object00[3456]/|Object068|Object08[02]|/F_\d|/W_\d|Hood_Base|Grille[456]/|Hood_Paint001')
INSIDE = re.compile(r'STEER_HR|/Interior|SeatBelt|Carbon1/carbon_int|Object00[2789]/|Object0(39|4[0]|5\d|6\d|7[0123]|84|95)|Object10[45]|Box00')
def look(n, m):
    """The slot a part goes to, by its node and material."""
    if m == 23: return mat('Caliper_blue', (0.012, 0.05, 0.22), 0.4, 0.75) if '/SUSP' in n else mat('Paint_body', (0.0007, 0.055, 0.024), 0.6, 0.7, paint=True)
    if '/WHEEL' in n:
        return {41: lambda: mat('Tyre', smooth=0.14, tex=24), 44: lambda: mat('Rim_silver', (0.42, 0.44, 0.46), 0.9, 0.74), 43: lambda: mat('Rim_dark', (0.035, 0.036, 0.038), 0.6, 0.62), 42: lambda: mat('Rim_black', (0.02, 0.02, 0.02), 0.2, 0.5), 34: lambda: mat('Badge_wheel', smooth=0.7, tex=20),
            37: lambda: mat('BrakeRotor_disc', metal=0.9, smooth=0.6, tex=23), 40: lambda: mat('BrakeRotor_disc', metal=0.9, smooth=0.6, tex=23)}.get(m, lambda: mat('Hub_dark', (0.03, 0.03, 0.03), 0.3, 0.4))()
    if '/SUSP' in n: return mat('Caliper_details', smooth=0.6, tex=18) if m == 32 else mat('Hub_dark', (0.03, 0.03, 0.03), 0.3, 0.4)
    if 'exhaust' in n: return mat('Exhaust_tip', (0.12, 0.12, 0.125), 1.0, 0.8) if m == 6 else mat('Exhaust_dark', (0.05, 0.05, 0.05), 0.9, 0.55)
    if INSIDE.search(n):
        if m in (14, 16): return mat('Interior_atlas', smooth=0.35, tex=7)
        if m == 11: return mat('Interior_atlas2', smooth=0.35, tex=6)
        if m == 19: return mat('Interior_hud2', smooth=0.6, tex=8)
        if m == 20: return mat('Interior_hud1', smooth=0.6, tex=9)
        if m == 22: return mat('Interior_belt', smooth=0.2, tex=10)
        return mat('Interior_dark', (0.022, 0.022, 0.023), 0, 0.35) if m in (6, 7, 21) else mat('Interior_grey', (0.05, 0.05, 0.052), 0, 0.35)
    if m == 5: return mat('Lens_cover', (0.6, 0.6, 0.6), 0, 0.98, glass=0.05) if re.search(r'Glass_0(05|10|17|19|21|22)|bump_front_g', n) else mat('Window_glass', (0.01, 0.011, 0.011), 0, 0.98, glass=0.45)
    if m == 3: return mat('TailLamp_red', (0.32, 0.006, 0.004), 0, 0.95, glass=0.6)
    if m == 4: return mat('Trim_black_glass', (0.006, 0.006, 0.006), 0, 0.92)
    if m == 2: return mat('Lamp_light', metal=0.3, smooth=0.75, tex=1)
    if m == 1: return mat('Lamp_drl', metal=0, smooth=0.7, tex=0)
    if m == 29: return mat('Reflector_front', smooth=0.8, tex=15)
    if m in (24, 25, 26): return mat(f'Grille_{m}', smooth=0.55, tex={24: 11, 25: 12, 26: 13}[m])
    if m == 27: return mat('Badge_body', metal=0.4, smooth=0.8, tex=14)
    if m == 31: return mat('Trim_carbon', smooth=0.85, tex=17)
    if 'Carbon2' in n: return mat('Roof_glossy', (0.008, 0.008, 0.009), 0, 0.93)
    if re.search(r'spoiler|Carbon1|Object01[12]/|skirts', n): return mat('Trim_glossy', (0.008, 0.008, 0.009), 0, 0.9)
    if 'Object016' in n: return mat('Undercarriage', (0.015, 0.015, 0.015), 0, 0.1)
    if m == 18: return mat('Trim_grey', (0.045, 0.045, 0.046), 0.2, 0.5)
    if m == 0: return mat('Plate_holder', (0.03, 0.03, 0.03), 0, 0.4)
    return mat('Trim_black', (0.014, 0.014, 0.014), 0, 0.5)
# the car frame: nose at -z, +x right, wheels round the middle, on the ground
W = {}
for p in P:
    if '/g_Tyre_' in p['name']: k = re.search(r'WHEEL_(..)', p['name'])[1]; W[k] = (p['pos'].min(0) + p['pos'].max(0)) / 2, (p['pos'][:, 1].max() - p['pos'][:, 1].min()) / 2
r = np.mean([v[1] for v in W.values()]); base = np.mean([v[0][1] for v in W.values()]) - r; mid = (W['LF'][0][2] + W['LR'][0][2]) / 2
car = lambda q: np.stack([-q[:, 0], q[:, 1] - base, -(q[:, 2] - mid)], 1)
NAME = {'LF': 'FL', 'RF': 'FR', 'LR': 'RL', 'RR': 'RR'}; piv = {NAME[k]: car(v[0][None])[0] for k, v in W.items()}; print('radius', round(float(r), 4), {k: np.round(v, 3).tolist() for k, v in piv.items()})
blob, off, meshes, rend, comps, kept = [], 0, [], [], {}, 0
def put(a):
    global off; b = a.tobytes(); o = off; blob.append(b); off += len(b); return o
# The file's car is lowered on 24-inch wheels with camber. Back to what BMW sells: 285/40 R20 in front, 295/35 R21 behind, track
# 1.684 / 1.660 m, brakes of 410 and 398 mm, the body at its normal height (1.51 m tall).
LIFT = 0.048
STOCK = {'F': dict(x=0.842, rim=0.267, rimw=0.268, tyre=0.368, width=0.290, disc=0.205 / 0.230), 'R': dict(x=0.830, rim=0.2797, rimw=0.293, tyre=0.370, width=0.303, disc=0.199 / 0.218)}
axle = {}
for k in piv:
    key = {v: q for q, v in NAME.items()}[k]; t = np.concatenate([car(p['pos']) for p in P if f'WHEEL_{key}' in p['name'] and '/g_Tyre_' in p['name']]); q = np.unique(np.round(t - piv[k], 5), axis=0); v = np.linalg.svd(q - q.mean(0), full_matrices=False)[2][2]; v = v * np.sign(v[0])
    e = np.array([1.0, 0, 0]); w_ = np.cross(v, e); c_ = v @ e; K_ = np.array([[0, -w_[2], w_[1]], [w_[2], 0, -w_[0]], [-w_[1], w_[0], 0]]); axle[k] = np.eye(3) + K_ + K_ @ K_ / (1 + c_)   # turns the wheel's own axis onto x
    q = (t - piv[k]) @ axle[k].T; axle[k + 'x'] = float(q[:, 0].min()), float(q[:, 0].max()); rr = np.concatenate([(car(p['pos']) - piv[k]) @ axle[k].T for p in P if f'WHEEL_{key}' in p['name'] and p['mat'] in (42, 43, 44)]); rr = rr[np.abs(rr[:, 2]) < 0.5]; axle[k + 'r'] = float(np.hypot(rr[:, 1], rr[:, 2]).max()), float(np.hypot(q[:, 1], q[:, 2]).max()); print(k, 'camber', round(float(np.degrees(np.arcsin(v[1]))), 2), 'toe', round(float(np.degrees(np.arcsin(v[2]))), 2), 'width', round(float(np.ptp(q[:, 0])), 3))
def stock(q, k, kind):
    """q: a wheel's points about its centre, straight; -> the same wheel in the standard size."""
    S = STOCK[k[0]]; r = np.hypot(q[:, 1], q[:, 2]); x0, x1 = axle[k + 'x']; mid_ = (x0 + x1) / 2; F0, T0 = axle[k + 'r']
    if kind == 'disc': return np.stack([(q[:, 0] - mid_) * 0.85, q[:, 1] * S['disc'], q[:, 2] * S['disc']], 1)
    g = np.where(r <= F0, r * S['rim'] / F0, S['rim'] + (r - F0) * (S['tyre'] - S['rim']) / (T0 - F0)); g = np.minimum(g, S['tyre']); f = g / np.maximum(r, 1e-6)
    wx = (S['width'] if kind == 'tyre' else S['rimw'] + 0.012) / (x1 - x0); return np.stack([(q[:, 0] - mid_) * wx, q[:, 1] * f, q[:, 2] * f], 1)
for p in P:
    n = p['name'] + '/'
    if SKIP.search(n): continue
    pos, nr = car(p['pos']), p['nrm'] * np.array([-1, 1, -1]); ix = p['idx'].astype(np.int32); w = re.search(r'/(WHEEL|SUSP)_(..)', n); path = 'Model/' + '/'.join(n.split('/')[3:5]); org = np.zeros(3)
    if w:
        k = min(piv, key=lambda q_: np.hypot(*(pos.mean(0) - piv[q_])[[0, 2]])); path = ('Wheel_' if w[1] == 'WHEEL' else 'Caliper_') + k; R = axle[k]; q = (pos - piv[k]) @ R.T; nr = nr @ R.T
        kind = 'disc' if w[1] == 'SUSP' or p['mat'] in (37, 40) or np.hypot(q[:, 1], q[:, 2]).max() < 0.24 and 'Tyre' not in n and p['mat'] not in (34, 41, 42, 43, 44) else 'tyre' if '/g_Tyre_' in n else 'rim'
        pos = stock(q, k, kind); org = np.array([STOCK[k[0]]['x'] * np.sign(piv[k][0]), STOCK[k[0]]['tyre'], piv[k][2]])
    else: pos = pos + [0, LIFT, 0]
    m = look(n, p['mat']); kept += len(ix); V = len(pos); o = off
    put((pos * [1, 1, -1]).astype('<f4')); put((nr * [1, 1, -1]).astype('<f4')); uv = p['uv'].copy(); uv[:, 1] = 1 - uv[:, 1]; put(uv.astype('<f4')); s = put(ix[:, [0, 2, 1]].astype('<i4'))
    rend.append(dict(path=path, mesh=len(meshes), mats=[m], m=[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, float(org[0]), float(org[1]), float(-org[2]), 1], en=1, shadow=1)); meshes.append(dict(name=n.split('/')[3], off=o, vc=V, n=1, t=0, uv=1, uv1=0, col=0, subs=[[s, ix.size]]))
rend.sort(key=lambda r: 0 if r['path'].startswith('Wheel_') else 1)
json.dump(dict(renderers=rend, meshes=meshes, materials=order), open(OUT + '/car.json', 'w')); json.dump(dict(ids={}, comps={}, tex={}), open(OUT + '/comps.json', 'w'))
with gzip.open(OUT + '/mesh.binz', 'wb', 6) as f: f.write(b''.join(blob))
print('triangles', kept, 'materials', len(order), 'MB', os.path.getsize(OUT + '/mesh.binz') >> 20)
ix = os.path.join(ROOT, 'public/cars/index.json'); I = json.load(open(ix)); I['cars'] = sorted(set(I['cars']) | {'M5'}); json.dump(I, open(ix, 'w'))

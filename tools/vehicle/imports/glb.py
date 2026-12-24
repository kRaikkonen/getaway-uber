"""A downloaded car as a source car like the exported ones:  python tools/vehicle/imports/glb.py <id> [out folder]
list.json says which file, how long the real car is; <id>.json (optional) puts right what was guessed wrong. See README.md.
Writes tools/vehicle/imports/out/<id>/ {car.json, comps.json, steer.json, info.json, mesh.binz, tex/}."""
import sys, os, re, io, json, gzip, shutil, string, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.append(HERE + '/..')
import numpy as np; from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from glbread import load
CARS = os.path.expanduser('~/Downloads/cars/').replace(os.sep, '/'); WHEELS = ['FL', 'FR', 'RL', 'RR']; T00 = time.time(); Image.MAX_IMAGE_PIXELS = None
# real wheelbases in metres, from memory: only to catch a wrong scale or wrong wheels
BASE = dict(explorerpd=3.025, chargerpd=3.052, crownvic=2.913, tahoepd=3.071, m3e30=2.565, m3e46=2.731, m3g80=2.857, m2g87=2.747, x5=2.975, rs4b7=2.648, rs7=2.93, rs3=2.631, ttrs=2.505, r8=2.65, c63s=2.84, gtr_pro=2.63, sl63=2.7, g63=2.89, s580=3.396, supra4=2.55, supra5=2.47, gr86=2.575, gryaris=2.56, camry=2.825, ek9=2.62, s2000=2.4, nsxr=2.53, r34=2.665, r35=2.78, z34=2.55, m3e92=2.761, m5e39=2.83, rs4b9=2.826, q5=2.82, e320=2.833, rav4=2.69, m4f82=2.812, m3g81=2.857, i8=2.8, e36=2.7, rs5=2.826, rsq8=2.998, gle63=2.935, cls53=2.939, chaser=2.73, prius=2.7, accord=2.83, dc2=2.57, r32=2.615, s13=2.475)
# class: (group in the car, name of the material, colour, metal, smoothness, keep the picture). None: as in the source
CLASS = dict(paint=('body', 'Paint_body', None, 0.6, 0.7, 0), paint2=('trim', 'Trim_glossy_paint', None, 0.3, 0.8, 0), livery=('livery', 'Livery_body', None, 0.1, 0.6, 1), window=('glass', 'Window_glass', (0.01, 0.011, 0.011), 0, 0.98, 0), lens=('glass', 'Lens_cover', (0.6, 0.6, 0.6), 0, 0.98, 0), amberlens=('glass', 'Lens_amber', (0.6, 0.25, 0.03), 0, 0.98, 0),
    taillens=('glass', 'TailLens_red', (0.3, 0.006, 0.004), 0, 0.95, 0), lamp=('lamps', 'Lamp_housing', None, None, None, 1), reflector=('lamps', 'Lamp_reflector', (0.62, 0.63, 0.65), 0.75, 0.88, 0), drl=('lamps', 'Lamp_drl', (0.72, 0.73, 0.75), 0, 0.8, 0), taillamp=('lamps', 'TailLamp_red', None, 0, 0.9, 1), interior=('interior', 'Interior', None, None, None, 1), decal=('interior', 'Interior_decal', None, 0, 0.4, 1), steering=('steering_wheel', 'Interior_wheel', None, None, None, 1),
    undercarriage=('floor', 'Undercarriage', None, 0, 0.1, 0), tyre=('wheel', 'Tyre', (0.0095, 0.0095, 0.01), 0, 0.14, 1), rim=('wheel', 'Rim', None, None, None, 1), disc=('wheel', 'BrakeRotor_disc', (0.42, 0.42, 0.43), 0.9, 0.62, 0), hub=('wheel', 'Hub', None, None, None, 0), caliper=('caliper', 'Caliper', None, 0.3, 0.6, 1),
    chrome=('trim', 'Chrome_trim', (0.66, 0.67, 0.68), 1, 0.9, 0), mirror=('mirrors', 'Mirror_glass', (0.72, 0.74, 0.76), 1, 0.98, 0), badge=('badges', 'Badge', None, None, None, 1), plate=('plates', 'Plate', None, 0, 0.55, 1), glossy=('trim', 'Trim_glossy', None, 0, 0.9, 0), black=('trim', 'Trim_black', None, None, 0.5, 1), grille=('trim', 'Grille', None, None, None, 1), carbon=('trim', 'Carbon', None, 0, 0.85, 1), trim=('trim', 'Trim_detail', None, None, None, 1), drop=None)
srgb = lambda c: [round(float(x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055), 4) for x in np.clip(c, 0, 1)]; lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)
WARN = []; LOG = []
def warn(*a): WARN.append(' '.join(map(str, a)))
def log(*a): LOG.append(' '.join(map(str, a))); print(*a)
def ring(p, w, axis=None):
    """Is this cloud (weights w) a ring about a level axle? -> centre, axis, radius, half width, or None."""
    if len(p) < 24: return None
    if axis is None:
        c = (p * w[:, None]).sum(0) / w.sum(); q = (p - c) * np.sqrt(w)[:, None]; e, U = np.linalg.eigh(q.T @ q); axis = U[:, np.argmax(abs(U[0]))]; axis = axis * np.sign(axis[0])
        if axis[0] < 0.8 or not e[0] < 0.75 * e[1] or e[1] < 0.6 * e[2]: axis = np.array([1.0, 0, 0])
        if abs(axis[1]) > 0.2: axis = np.array([1.0, 0, 0])
    a = axis / np.linalg.norm(axis); y = np.cross([0, 0, 1.0], a); y = np.cross(a, np.cross([0, 1.0, 0], a)); y /= np.linalg.norm(y); z = np.cross(a, y); Q = np.c_[p @ a, p @ y, p @ z]; c = (Q.min(0) + Q.max(0)) / 2; d = Q.max(0) - Q.min(0)
    if not (0.45 < d[1] < 1.0 and 0.45 < d[2] < 1.0 and abs(d[1] - d[2]) < 0.09 * max(d[1:]) and d[0] < 0.48): return None
    t = np.arctan2(Q[:, 1] - c[1], Q[:, 2] - c[2]); r = np.hypot(Q[:, 1] - c[1], Q[:, 2] - c[2]); b = np.minimum(((t + np.pi) / (2 * np.pi) * 24).astype(int), 23); m = np.zeros(24); np.maximum.at(m, b, r); R = np.median(m)
    if (m > 0.9 * R).sum() < 22 or (m < 1.1 * R).sum() < 22: return None
    s = Q[:, 0][r > 0.6 * R]; return a * (s.min() + s.max()) / 2 + y * c[1] + z * c[2], a, float(max(d[1:]) / 2), float((s.max() - s.min()) / 2)
def frame(p, W):
    """Points in a wheel's own frame: x along the axle, y up."""
    a = W['axis']; y = np.cross(a, np.cross([0, 1.0, 0], a)); y /= np.linalg.norm(y); z = np.cross(a, y); return (p - W['c']) @ np.stack([a, y, z], 1)
def words(names):
    """Material names without what they all begin with, in small letters with the words apart."""
    out = []; pre = os.path.commonprefix(names) if len(names) > 4 else ''
    for n in names: s = n[len(pre):] if len(n) > len(pre) else n; s = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s).lower(); out.append(s)
    return out
def main():
    car = sys.argv[1]; L = json.load(open(HERE + '/list.json', encoding='utf-8'))[car]; cf = f'{HERE}/{car}.json'; CFG = json.load(open(cf, encoding='utf-8')) if os.path.exists(cf) else {}
    OUT = sys.argv[2] if len(sys.argv) > 2 else f'{HERE}/out/{car}'; length = CFG.get('length', L[1]); J, P, MT, image = load(CARS + L[0] + '.glb'); NM = words([m['name'] for m in MT])
    # ---- one soup: vertices, triangles, their part and material
    dropped = {}; P = [p for p in P if len(p['idx'])]; A = np.concatenate([p['pos'][p['idx'][:, 0]] for p in P]); span = np.percentile(A, 99.5, 0) - np.percentile(A, .5, 0); keep = []
    for p in P:
        lo, hi = p['pos'].min(0), p['pos'].max(0); d = hi - lo; full = p['name'] + ' ' + MT[p['mat']]['name']; flat = d[1] < 0.02 * span.max(); big = max(d[0], d[2]) > 0.8 * span.max() and min(d[0], d[2]) > 0.3 * span.max()
        bad = 'drop_part' in CFG and re.search(CFG['drop_part'], full, re.I) or flat and (big and len(p['idx']) < 5000 or re.search('shadow|ground', full, re.I)) or d.max() > 1.35 * span.max() or re.search(r'shadow_?plane|groundplane|hitbox|collision', full, re.I)
        m = MT[p['mat']]; bad = bad or m['mode'] == 'BLEND' and m['alpha'] < 0.02
        if bad: dropped['plane/invisible'] = dropped.get('plane/invisible', 0) + len(p['idx'])
        else: keep.append(p)
    P = keep; o = np.cumsum([0] + [len(p['pos']) for p in P]); V = np.concatenate([p['pos'] for p in P]); N = np.concatenate([p['nrm'] for p in P]); U = np.concatenate([p['uv'] for p in P]); I = np.concatenate([p['idx'] + a for p, a in zip(P, o)]); PT = np.repeat(np.arange(len(P)), [len(p['idx']) for p in P]); M = np.array([p['mat'] for p in P])[PT]
    # ---- length along z, real size
    up = CFG.get('up', 'y')
    if up == 'z': V = V[:, [0, 2, 1]] * [1, 1, -1]; N = N[:, [0, 2, 1]] * [1, 1, -1]
    ex = np.array([bool(re.search(r'plate|antenna|aerial|licen|manufact', NM[p['mat']] + p['name'].split('/')[-1].lower())) for p in P])[PT]
    if 'length_without' in CFG: ex |= np.array([bool(re.search(CFG['length_without'], p['name'] + ' ' + MT[p['mat']]['name'], re.I)) for p in P])[PT]
    body = V[I[~ex]].reshape(-1, 3); lo, hi = body.min(0), body.max(0); pl, ph = np.percentile(body, [.01, 99.99], 0)
    for k in range(3):                                                            # single stray points
        if ph[k] - pl[k] < 0.93 * (hi - lo)[k]: lo[k], hi[k] = pl[k], ph[k]; warn('stray geometry along', 'xyz'[k], '- length from the 99.98 % box')
    turned = hi[0] - lo[0] > hi[2] - lo[2]
    if turned: V = V[:, [2, 1, 0]] * [-1, 1, 1]; N = N[:, [2, 1, 0]] * [-1, 1, 1]; lo, hi = np.array([-hi[2], lo[1], lo[0]]), np.array([-lo[2], hi[1], hi[0]])
    S = CFG.get('scale', length / (hi[2] - lo[2])); mid = (lo + hi) / 2; mid[1] = lo[1]; V = (V - mid) * S; box = (hi - lo) * S
    # ---- connected pieces (within one part, points 0.1 mm apart are one)
    q = np.round(V / 1e-4).astype(np.int64); q -= q.min(0); pv = np.repeat(np.arange(len(P)), [len(p['pos']) for p in P]).astype(np.int64); d = q.max(0) + 1
    key = (q[:, 0] * d[1] + q[:, 1]) * d[2] + q[:, 2]; _, w = np.unique(key, return_inverse=True); _, w = np.unique(w.ravel() * len(P) + pv, return_inverse=True); w = w.ravel(); n = w.max() + 1
    g = coo_matrix((np.ones(2 * len(I), bool), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), shape=(len(V),) * 2); g = coo_matrix((np.ones(2 * len(I), np.int8), (np.r_[w[I[:, 0]], w[I[:, 1]]], np.r_[w[I[:, 1]], w[I[:, 2]]])), shape=(n, n)); nc, l = connected_components(g, False); C = l[w[I[:, 0]]]; _, C = np.unique(C, return_inverse=True); C = C.ravel()
    def cut(C, sel):
        """The chosen triangles of every piece become pieces of their own."""
        C = C * 2 + sel; _, C = np.unique(C, return_inverse=True); return C.ravel()
    def stats(C):
        T = V[I]; nc = C.max() + 1; first = np.zeros(nc, int); first[C[::-1]] = np.arange(len(C))[::-1]; LO = np.full((nc, 3), 99.0); HI = -LO
        for k in range(3): np.minimum.at(LO[:, k], C, T[..., k].min(1)); np.maximum.at(HI[:, k], C, T[..., k].max(1))
        fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) / 2; ar = np.linalg.norm(fn, axis=1); a = np.maximum(np.bincount(C, ar, nc), 1e-12); return dict(T=T, nc=nc, MAT=M[first], PART=PT[first], CNT=np.bincount(C, minlength=nc), LO=LO, HI=HI, ar=ar, A=a, fn=fn, MID=np.stack([np.bincount(C, ar * T[..., k].mean(1), nc) for k in range(3)], 1) / a[:, None])
    st = stats(C)
    # ---- the four wheels: rings about a level axle standing on the ground, one in every quarter
    LO, HI = st['LO'], st['HI']; Hc = np.percentile(V[:, 1], 99.9); TYR = re.compile(r'^(?!.*(hub|disk|disc|brake|rim|rotor)).*(tire|tyre|tyer|michelin|goodyear|pneu|pirelli)'); WHN = re.compile(r'wheel|rim|tire|tyre|tyer'); cen = st['T'].mean(1); quad = (cen[:, 0] > 0) * 1 + (cen[:, 2] > 0) * 2; cq = (st['MID'][:, 0] > 0) * 1 + (st['MID'][:, 2] > 0) * 2
    def test(sel):
        t = st['T'][sel]; a = st['ar'][sel]; p = np.concatenate([t.mean(1), (t[:, 0] + t[:, 1]) / 2, (t[:, 1] + t[:, 2]) / 2, (t[:, 0] + t[:, 2]) / 2, t.reshape(-1, 3)]); return ring(p, np.concatenate([a, a, a, a, np.repeat(a / 3, 3)]) + 1e-9)
    found = {k: [] for k in range(4)}; dd = HI - LO; order = np.argsort(C, kind='stable'); start = np.r_[0, np.cumsum(st['CNT'])]
    for c in np.flatnonzero((dd[:, 1] > .45) & (dd[:, 1] < 1) & (dd[:, 2] > .45) & (dd[:, 2] < 1.05) & (dd[:, 0] < .75) & (LO[:, 1] < .2) & (st['CNT'] > 20) & (abs(st['MID'][:, 0]) > .3)):
        r = test(order[start[c]:start[c + 1]])
        if r: found[cq[c]].append((*r, st['MAT'][c]))
    low = cen[:, 1] < 0.8
    for grp, val in (('mat', M), ('tyre', np.array([bool(TYR.search(NM[p['mat']])) for p in P])[PT] - 1), ('node', PT)):
        for v_ in np.unique(val):
            if v_ < 0 or grp == 'node' and not WHN.search((P[v_]['name'].split('/')[-1] + NM[P[v_]['mat']]).lower()): continue
            s0 = (val == v_) & low; s0 &= (cen[:, 1] < 0.8)
            for k in range(4):
                s = s0 & (quad == k)
                if s.sum() > 20 and not (grp == 'node' and s.sum() < 100):
                    x = st['T'][s]; e = x.reshape(-1, 3); e = e.max(0) - e.min(0)
                    if e[1] < 1 and .45 < e[1] and e[0] < .75 and .45 < e[2] < 1.1:
                        r = test(s)
                        if r: found[k].append((*r, M[s][0]))
    W = {}; dbg = {}
    for k in range(4):
        f = [x for x in found[k] if x[2] < 0.52]
        if not f: continue
        f = [x for x in f if x[0][1] - x[2] < .05] or f; R = max(x[2] for x in f); f = [x for x in f if x[2] > 0.985 * R]; best = max(f, key=lambda x: x[3]); W[k] = dict(c=best[0], axis=best[1], R=best[2], hw=best[3], mat=best[4])
    for k, v_ in CFG.get('wheels', {}).items():                                   # by hand, in the car's frame as reported (before it is turned round)
        W[{'0': 0, '1': 1, '2': 2, '3': 3}[k]] = dict(c=np.array(v_['c'], float), axis=np.array(v_.get('axis', [1, 0, 0]), float), R=v_['r'], hw=v_.get('hw', .12), mat=-1)
    if len(W) < 4: warn('wheels found:', len(W), 'of 4')
    if len(W) < 2 or not ({0, 1} & set(W) and {2, 3} & set(W)): report_fail(car, box, S); return
    for k in range(4):
        if k not in W: o_ = W.get(k ^ 1); W[k] = {**o_, 'c': o_['c'] * [-1, 1, 1], 'axis': o_['axis'] * [1, -1, -1], 'guess': True}
    # ---- what each triangle looks like: its picture's colour there
    pics = {}
    def pic(k):
        if k not in pics:
            im = Image.open(io.BytesIO(image(k))); al = im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info; im = im.convert('RGBA'); s = im.copy(); s.thumbnail((1024, 1024)); pics[k] = (im, np.asarray(s, np.float32) / 255, al)
        return pics[k]
    col = np.array([m['color'] for m in MT]); TC = col[M].astype(np.float32); TM = np.array([m['metal'] for m in MT], np.float32)[M]; TR = np.array([m['rough'] for m in MT], np.float32)[M]
    for m in MT:                                                                  # metal and roughness are in a picture too
        s = np.flatnonzero(M == m['i'])
        if len(s) and m['mr'] is not None: a = pic(m['mr'])[1]; x = U[I[s]].mean(1); x = x - np.floor(x); q = a[np.minimum((x[:, 1] * a.shape[0]).astype(int), a.shape[0] - 1), np.minimum((x[:, 0] * a.shape[1]).astype(int), a.shape[1] - 1)]; TM[s] = q[:, 2] * m['metal']; TR[s] = q[:, 1] * m['rough']
    TA = np.array([m['alpha'] for m in MT], np.float32)[M]; uvc = U[I].mean(1); FLAT = {}; AL = {}; TILE = {}
    for m in MT:
        s = np.flatnonzero(M == m['i'])
        if not len(s) or m['image'] is None: continue
        im, a, al = pic(m['image']); wt = st['ar'][s] + 1e-12; smp = []
        for f in ([1 / 3] * 3, [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]):
            x = np.einsum('tcd,c->td', U[I[s]], f); x = x - np.floor(x); smp.append(a[np.minimum((x[:, 1] * a.shape[0]).astype(int), a.shape[0] - 1), np.minimum((x[:, 0] * a.shape[1]).astype(int), a.shape[1] - 1)])
        smp = np.stack(smp); c3 = lin(smp[..., :3]); TC[s] = c3.mean(0) * col[m['i']]; al4 = smp[..., 3] * m['alpha']; TA[s] = al4.mean(0) if m['mode'] != 'OPAQUE' else 1; av = (smp[..., :3].mean(0) * wt[:, None]).sum(0) / wt.sum(); FLAT[m['i']] = float(np.sqrt((((smp[..., :3] - av) ** 2).mean((0, 2)) * wt).sum() / wt.sum())); q = smp[..., 3]; AL[m['i']] = (float((q.mean(0) * wt).sum() / wt.sum()), float(((q < .35).mean(0) * wt).sum() / wt.sum()), float(((q > .75).mean(0) * wt).sum() / wt.sum())); u_ = U[I[s]].reshape(-1, 2); TILE[m['i']] = float((np.percentile(u_, 99, 0) - np.percentile(u_, 1, 0)).max())
    # ---- which end is the nose
    vote = []; g_ = lambda rx, k=None: np.array([bool(re.search(rx, NM[p['mat']] + ('' if k else '|' + '/'.join(p['name'].split('/')[-3:]).lower()))) for p in P])[PT]; zc = cen[:, 2]; ar = st['ar']; wz = np.mean([W[k]['c'][2] for k in range(4)]); out = abs(zc - wz) > 0.9
    def ends(sel, w, what, s):                                                    # s: +1 the chosen lie at the tail
        if (sel & out).sum() < 8: return
        z = np.sign(zc[sel & out] - wz) @ ar[sel & out] / max(ar[sel & out].sum(), 1e-9)
        if abs(z) > .3: vote.append((round(float(s * z * w), 2), what))
    col = np.array([m['color'] for m in MT]); red = (col[:, 0] > .05) & (col[:, 0] > 5 * col[:, 1]) & (col[:, 0] > 5 * col[:, 2]) & np.array([m['alpha'] < .97 or m['trans'] > .1 for m in MT]); ends(red[M], 4, 'red glass', 1)
    ends(g_(r'tail_?l|rear_?l(ight|amp)|brake_?light|red_?gl|glass_red|taill|r_lights|reverse', 1), 3, 'tail lamps', 1); ends(g_(r'head_?l|headl|fog_?l|drl', 1), 3, 'head lamps', -1); ends(g_(r'bumper_?f|front_?bump|bonnet|hood|fender_f|f_bump'), 2, 'front bumper/bonnet', -1); ends(g_(r'bumper_?r|rear_?bump|trunk|bootlid|tailgate|spoiler|diffuser|exhaust_?tip'), 2, 'boot/rear bumper', 1)
    for a, b in ((0, 1), (2, 3)):
        t = [np.degrees(np.arctan2(W[k]['axis'][2], W[k]['axis'][0])) for k in (a, b)]
        if min(map(abs, t)) > 4 and t[0] * t[1] > 0: vote.append((4 if a == 0 else -4, 'steered wheels'))
    mir = g_('mirror', 1) & (abs(cen[:, 0]) > .7) & (cen[:, 1] > .6) & (cen[:, 1] < 1.5)
    if mir.sum() > 1: f = st['fn'][mir]; nz = (N[I[mir]].mean(1)[:, 2] * ar[mir]).sum() / ar[mir].sum(); vote.append((round(float(nz * 2.5), 2), 'mirror glass looks')); 
    rs = (TC[:, 0] > .05) & (TC[:, 0] > 5 * TC[:, 1]) & (TC[:, 0] > 5 * TC[:, 2]) & (cen[:, 1] > .3) & (cen[:, 1] < .8 * Hc); ends(rs, 1.5, 'red surfaces', 1)
    Zt, Yt = V[I[:, 0], 2], V[I[:, 0], 1]; ln = box[2]; tp = [np.percentile(Yt[(Zt * s_ > ln * .5 - .24 * ln) & (Zt * s_ < ln * .5 - .1 * ln)], 97) if ((Zt * s_ > ln * .26) & (Zt * s_ < ln * .4)).sum() > 20 else 0 for s_ in (1, -1)]; vote.append((round(float(np.clip((tp[0] - tp[1]) * 8, -1.5, 1.5)), 2), 'the tail is the higher end'))
    gl = np.array([m['alpha'] < .97 or m['trans'] > .1 for m in MT])[M] & (cen[:, 1] > .72 * Hc) & ~red[M]
    if gl.sum() > 4: vote.append((round(float(np.clip((zc[gl] @ ar[gl] / ar[gl].sum() - wz) * 5, -1.5, 1.5)), 2), 'cabin behind the middle'))
    sw = g_(r'steering|steer_?w|_sw_|volant'); seat = g_(r'seat|chair')
    if sw.sum() > 20 and seat.sum() > 20: vote.append((3 * float(np.sign(np.median(zc[seat]) - np.median(zc[sw]))), 'wheel before seats'))
    score = sum(v_ for v_, _ in vote); flip = score < 0
    log('nose votes', vote); 
    if 'yaw' in CFG: flip = {0: False, 180: True}[CFG['yaw']]
    elif abs(score) < 1.2: warn('nose uncertain', round(score, 1), vote, '- set yaw')
    if flip:
        r_ = np.array([-1, 1, -1]); V = V * r_; N = N * r_; W = {k ^ 3: {**w_, 'c': w_['c'] * r_, 'axis': np.array([1, -1, 1]) * w_['axis']} for k, w_ in W.items()}
    W = {n_: W[k] for k, n_ in enumerate(WHEELS)}
    # ---- the car's own frame: between the wheels, on the ground
    zF, zR = (np.mean([W[a]['c'][2], W[b]['c'][2]]) for a, b in (('FL', 'FR'), ('RL', 'RR'))); R = {a: np.mean([W[a + b]['R'] for b in 'LR']) for a in 'FR'}; yg = {a: np.mean([W[a + b]['c'][1] for b in 'LR']) - R[a] for a in 'FR'}; wb = zR - zF; k_ = BASE.get(car)
    if 'wheelbase' in CFG: f = CFG['wheelbase'] / wb; V *= f; wb *= f; zF *= f; zR *= f; S *= f; box = box * f; R = {a: b * f for a, b in R.items()}; yg = {a: b * f for a, b in yg.items()}; [W[k].update(c=W[k]['c'] * f, R=W[k]['R'] * f, hw=W[k]['hw'] * f) for k in W]
    elif k_ and abs(wb / k_ - 1) > .02: warn(f'wheelbase {wb:.3f} against {k_} real ({(wb / k_ - 1) * 100:+.1f} %): the length has something else in it, or the model is out of shape; "wheelbase": {k_} scales by it')
    if abs(yg['F'] - yg['R']) > .012: warn(f"the axles stand {abs(yg['F'] - yg['R']) * 1e3:.0f} mm apart in height")
    a_ = np.arctan2(yg['R'] - yg['F'], wb) if abs(yg['F'] - yg['R']) > .004 and not CFG.get('no_level') else 0                        # level it
    ca, sa = np.cos(a_), np.sin(a_); lev = lambda p: np.stack([p[..., 0], p[..., 1] * ca - p[..., 2] * sa, p[..., 1] * sa + p[..., 2] * ca], -1); x0 = np.mean([W[k]['c'][0] for k in WHEELS]); V = lev(V); N = lev(N)
    for k in W: W[k]['c'] = lev(W[k]['c']); W[k]['axis'] = lev(W[k]['axis'])
    sh = np.array([x0, np.mean([W[k]['c'][1] - W[k]['R'] for k in WHEELS]), np.mean([W[k]['c'][2] for k in WHEELS])]); V = V - sh
    for k in W: W[k]['c'] = W[k]['c'] - sh
    track = {a: np.mean([abs(W[a + b]['c'][0]) for b in 'LR']) for a in 'FR'}; PIV = {k: np.array([track[k[0]] * (1 if k[1] == 'R' else -1), R[k[0]], wb / 2 * (1 if k[0] == 'R' else -1)]) for k in WHEELS}; toe = {k: float(np.degrees(np.arctan2(W[k]['axis'][2], W[k]['axis'][0]))) for k in WHEELS}; camber = {k: float(np.degrees(np.arcsin(W[k]['axis'][1]))) for k in WHEELS}
    for k in WHEELS:
        if abs(toe[k]) < 1.2 and abs(camber[k]) < 1.2: W[k]['axis'] = np.array([1.0, 0, 0])
        off = np.abs(W[k]['c'] - PIV[k]).max()
        if off > .03 and k not in ('_',): warn(f'wheel {k} is {off * 100:.0f} cm off its mirror place')
    if not all(.28 < r_ < .42 for r_ in R.values()): warn('tyre radius', {a: round(float(b), 3) for a, b in R.items()}, 'outside 0.28-0.42')
    if abs(R['F'] / R['R'] - 1) > .015: log('front and rear tyres differ:', {a: round(float(b), 3) for a, b in R.items()})
    kind = {}                                                                     # solid | glass | cut (a picture with holes)
    for m in MT:
        i = m['i']; k = 'solid'
        if m['mode'] == 'MASK': k = 'cut' if i in AL and AL[i][1] > .02 else 'solid'
        elif m['mode'] == 'BLEND' or m['trans'] > .1:
            if i in AL and m['alpha'] > .9 and m['trans'] <= .1: k = 'solid' if AL[i][0] > .97 else 'cut' if AL[i][2] > .08 or AL[i][1] > .3 else 'glass'
            else: k = 'glass' if m['alpha'] < .97 or m['trans'] > .1 else 'solid'
            if re.search('glass|window|lens', NM[i]) and k == 'cut' and AL[i][1] < .5: k = 'glass'
        kind[i] = k
    for i, k in CFG.get('kind', {}).items(): [kind.__setitem__(m['i'], k) for m in MT if str(m['i']) == i or not i.isdigit() and re.search(i, m['name'], re.I)]
    # ---- cuts asked for by the config; then the pieces for good
    st = stats(C)
    for r_ in CFG.get('rules', []):
        if r_.get('cut'): C = cut(C, rule(r_, MT, P, M, PT, st['T'].mean(1), TC, None)); 
    st = stats(C); LO, HI, MID, CNT, AREA, MAT, PART, T, nc = (st[k] for k in ('LO', 'HI', 'MID', 'CNT', 'A', 'MAT', 'PART', 'T', 'nc')); ar = st['ar']; COL = np.stack([np.bincount(C, ar * TC[:, k], nc) for k in range(3)], 1) / AREA[:, None]; MET = np.bincount(C, ar * TM, nc) / AREA; ROU = np.bincount(C, ar * TR, nc) / AREA
    # ---- exact doubles
    k_ = np.sort(np.round(T.mean(1) / 2e-4).astype(np.int64) @ np.array([1, 1 << 20, 1 << 40]))
    key = np.round(T.mean(1) / 2e-4).astype(np.int64) @ np.array([1, 1 << 20, 1 << 40]); key = key * 4 + (np.sign(np.einsum('td,td->t', st['fn'], [[1.0, .37, .11]])) > 0); prio = np.array([dict(solid=0, cut=1, glass=2)[kind[m]] for m in M]); o_ = np.lexsort((prio, key)); ks = key[o_]; dup = np.zeros(len(I), bool); dup[o_[1:]] = (ks[1:] == ks[:-1]) & (abs(ar[o_[1:]] - ar[o_[:-1]]) < 1e-9 + .02 * ar[o_[1:]])
    # ---- wheels: pieces wholly inside a tyre's cylinder
    CLS = np.full(nc, '', object); NODE = np.full(nc, '', object); LOWC = np.zeros(nc, bool); low = (HI[:, 1] < 1.05) & (LO[:, 1] > -.05); solid = np.array([kind[m] != 'glass' or bool(re.search('rim|wheel|tire|tyre|brake|badge|calip', NM[m])) for m in MAT]); order = np.argsort(C, kind='stable'); start = np.r_[0, np.cumsum(CNT)]; tri = lambda c: order[start[c]:start[c + 1]]
    split = []; wheelinfo = {}
    for w_ in WHEELS:
        W_ = W[w_]; rad, hw = W_['R'], W_['hw']; ins = np.flatnonzero(low & solid & (np.abs(MID - W_['c']) < [.45, rad, rad]).all(1)); got = []; sg = 1 if w_[1] == 'R' else -1
        for c in ins:
            t = tri(c); q = frame(T[t].reshape(-1, 3), W_); r = np.hypot(q[:, 1], q[:, 2]); q3 = q.reshape(-1, 3, 3); rin = min(r.min(), *[np.hypot(e_[:, 1], e_[:, 2]).min() for e_ in (q3.mean(1), (q3[:, 0] + q3[:, 1]) / 2, (q3[:, 1] + q3[:, 2]) / 2, (q3[:, 0] + q3[:, 2]) / 2)]); x = q[:, 0] * sg                       # x: + outwards
            tyn = bool(TYR.search(NM[MAT[c]]))
            if r.max() > rad * 1.015 + .002 or x.max() > hw + .05 or x.min() < -hw - (.02 if tyn else .09): continue
            b = np.minimum(((np.arctan2(q[:, 1], q[:, 2]) + np.pi) / (2 * np.pi) * 36).astype(int), 35); cov = len(set(b.tolist())) / 36; a = ar[t]; axl = float(np.abs(st['fn'][t] @ W_['axis']).sum() / max(a.sum(), 1e-12)); cy = (q.reshape(-1, 3, 3).mean(1) * a[:, None]).sum(0) / max(a.sum(), 1e-12); got.append(dict(c=c, axl=axl, r0=rin, r1=r.max(), x0=x.min(), x1=x.max(), cov=cov, cy=cy, rc=float(np.hypot(cy[1], cy[2])), a=float(AREA[c]), n=int(CNT[c]), m=int(MAT[c])))
        many = lambda g: sum(1 for h in got if h['m'] == g['m'] and abs(h['n'] - g['n']) <= .03 * g['n'] and abs(h['r1'] - g['r1']) < .006 and abs(h['a'] - g['a']) < .06 * g['a']) >= 3
        cal = [g for g in got if re.search('calip|calliper|brembo|calip', NM[g['m']] + P[PART[g['c']]]['name'].split('/')[-1].lower())]
        # what stands on one side of the axle and is not one of several alike: the caliper
        cand = [g for g in got if g not in cal and g['cov'] < .5 and g['rc'] > .25 * rad and g['r1'] < .82 * rad and g['r0'] > .12 * rad and g['x1'] < hw * .75 and not TYR.search(NM[g['m']]) and g['n'] >= 12 and not many(g)]
        sect = lambda g: np.arctan2(g['cy'][1], g['cy'][2])
        if cal and any(g['cov'] < .6 for g in cal): cal = [g for g in cal if g['cov'] < .75]; 
        elif cand: big = max(cand, key=lambda g: g['a']); cal = [big] if big['a'] > .004 else []
        if cal and not CFG.get('no_caliper'):
            big = max(cal, key=lambda g: g['a']); bx = [min(big['x0'], *[g['x0'] for g in cal]) - .012, max(big['x1'], *[g['x1'] for g in cal]) + .012]
            for g in got:
                if g not in cal and g['cov'] < .4 and g['x0'] > bx[0] and g['x1'] < bx[1] and g['r1'] < big['r1'] + .015 and g['r0'] > big['r0'] - .02 and abs((sect(g) - sect(big) + np.pi) % (2 * np.pi) - np.pi) < big['cov'] * np.pi + .1 and not many(g): cal.append(g)
        else: cal = []
        ids = {id(g) for g in cal}; nm = {}
        for g in got:
            c, n_ = g['c'], NM[g['m']]; NODE[c] = ('Caliper_' if id(g) in ids else 'Wheel_') + w_; lum = COL[c].max(); inn = g['r0'] / rad
            if id(g) in ids: k = 'caliper'
            elif TYR.search(n_) and not (inn < .3 and g['cov'] > .9) or g['r1'] > .92 * rad and inn > .55 or inn > .74 and lum < .12: k = 'tyre'
            elif g['r1'] > .92 * rad and g['cov'] > .8: k = 'rim'; split.append((c, w_)); 
            elif re.search('disc|disk|rotor', n_) and not (g['r1'] > .72 * rad and g['x1'] > .03) or g['cov'] > .95 and g['r1'] < .66 * rad and g['r1'] > .3 * rad and g['x1'] - g['x0'] < .055 and g['x1'] < hw * .6 and g['a'] > .02 or g['axl'] > .7 and .4 * rad < g['r1'] < .72 * rad and g['x1'] < hw * .25 and g['x1'] - g['x0'] < .06 and g['a'] > 8e-4: k = 'disc'
            elif re.search('disc|disk|rotor|brake', n_): k = 'hub'
            elif re.search('badge|logo|emblem', n_): k = 'badge'
            elif g['r1'] < .3 * rad and g['x1'] < hw * .3 or g['x1'] < hw * .1 and g['r1'] < .66 * rad: k = 'hub'
            else: k = 'rim'
            CLS[c] = k; nm[k] = nm.get(k, 0) + g['n']
        wheelinfo[w_] = nm
        if 'tyre' not in nm and not any(x[1] == w_ for x in split): warn(f'wheel {w_}: no tyre piece')
        if 'rim' not in nm: warn(f'wheel {w_}: no rim')
    if split:                                                                    # rim and tyre in one piece: parted by distance and darkness
        sel = np.zeros(len(I), bool)
        for c, w_ in split: t = tri(c); q = frame(T[t].mean(1), W[w_]); r = np.hypot(q[:, 1], q[:, 2]) / W[w_]['R']; sel[t] = r > CFG.get('rim_radius', .74)
        if sel.any(): warn('rim and tyre are one piece: parted at', CFG.get('rim_radius', .74), 'of the radius (rim_radius)'); old = C; C = cut(C, sel); f_ = np.zeros(C.max() + 1, int); f_[C] = old; s_ = np.zeros(C.max() + 1, bool); s_[C] = sel; CLS = CLS[f_]; NODE = NODE[f_]; LOWC = LOWC[f_]; CLS[s_] = 'tyre'; st = stats(C); LO, HI, MID, CNT, AREA, MAT, PART, T, nc = (st[k] for k in ('LO', 'HI', 'MID', 'CNT', 'A', 'MAT', 'PART', 'T', 'nc')); ar = st['ar']; COL = np.stack([np.bincount(C, ar * TC[:, k], nc) for k in range(3)], 1) / AREA[:, None]; MET = np.bincount(C, ar * TM, nc) / AREA; ROU = np.bincount(C, ar * TR, nc) / AREA
    # ---- how much of a piece shows from outside with the windows shut
    H_ = .012; k = np.clip(np.ceil(ar / 7e-5), 1, 3000).astype(int); rng = np.random.default_rng(1); ww = np.repeat(np.arange(len(T)), k); u, v_ = rng.random((2, len(ww))); f = u + v_ > 1; u[f], v_[f] = 1 - u[f], 1 - v_[f]; p = (T[ww, 0] + (T[ww, 1] - T[ww, 0]) * u[:, None] + (T[ww, 2] - T[ww, 0]) * v_[:, None]).astype(np.float32); pw = ar[ww] / k[ww]; seen = np.zeros(len(p), bool); ex_ = np.abs(p).max() + .1
    for e, n in ((0.05, 10), (0.45, 8), (1.0, 4)):
        for a in np.arange(n) * 2 * np.pi / n + e:
            d = np.array([np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)]); x = np.cross(d, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, d); nx = int(4 * ex_ / H_) + 2; key = ((p @ x.astype('f4') + 2 * ex_) / H_).astype(np.int64) * nx + ((p @ y.astype('f4') + 2 * ex_) / H_).astype(np.int64); z = p @ d.astype('f4'); top = np.full(nx * nx, -99.0, np.float32); np.maximum.at(top, key, z); seen |= z > top[key] - .014
    VIS = np.bincount(C[ww], pw * seen, nc) / np.maximum(np.bincount(C[ww], pw, nc), 1e-12); SEEN = np.bincount(C[ww], pw * seen, nc)
    RX = [(k, re.compile(v_)) for k, v_ in (('interior', r'(^|_)int(erior|ern|er)?(?=_|\d|$)|interi|cabin|dash|seat|leather|lether|cuero|alcant|carpet|tapete|cloth|fab[lr]ic|suede|headliner|gauge|steer|stitch|costura|speaker|pedal|belt|screen|display|navig|tela|momo|airbag|vent|shifter|digital|cockpit|obc|clocks|moket'), ('engine', r'engine|motor|mechanic|suspen|chass?i|under_?(body|carr|carriage|carrier)|heatshield|bottom|radiator|frame_under|internals'), ('mirror', r'mirror|mirr'), ('plate', r'licen[cs]e|(^|_)plate|number_?pl|manufacturer_?plate|matricul|nummer'), ('badge', r'badge|logo|emblem|letter|decal|symbol|text(?!ure)|sticker'), ('lamp', r'light|lamp|headl|taill|(^|_)led|drl|bulb|reflect|indicat|signal|(^|_)fara|running|beam|emis|glow|chmsl|emerg|siren|strobe'), ('grille', r'grill|grid|grile|mesh(?!es)|honeycomb|vent'), ('carbon', r'carbon|kevlar'), ('chrome', r'chrom|crome|chorme|alumin|(^|_)alu(_|$)|steel|silver|polish'), ('glossy', r'gloss|shin|black_?gl|blackout|glass_surr|window_border'), ('black', r'black|rubber|plast|plact|bumper|weather|frame|matte|seal|trim|base(?!d)|misc'))]
    def named(i):
        n = NM[i]
        for k, rx in RX:
            if rx.search(n): return k
        return None
    MN = [named(i) for i in range(len(MT))]; unsure = {}
    # ---- paint: by name, else what covers the most of the outside
    PAINT = re.compile(r'paint|(?<!b)lack|kaross|carros|bodycol|body_?col|^body(?![a-z])|_body(_mat|_?\d*$)|primary_body'); free = CLS == ''; Hc = HI[free, 1].max(); vism = np.bincount(MAT[free], SEEN[free], len(MT)); opaque = np.array([kind[m['i']] == 'solid' for m in MT]); cand = vism * opaque
    if 'paint' in CFG: main_ = [m['i'] for m in MT if any(str(m['i']) == str(x) or not str(x).isdigit() and re.search(str(x), m['name'], re.I) for x in np.atleast_1d(CFG['paint']))]
    else:
        nmd = [i for i in range(len(MT)) if PAINT.search(NM[i]) and not re.search('calip|(^|_)int_|third|secondary|black_?paint', NM[i]) and cand[i] > .06 * cand.max()]; big = int(np.argmax(cand)); an_ = [i for i in range(len(MT)) if MN[i] in (None, 'black') and not re.search('plast|rubber|black|glass|detail|tire|wheel', NM[i]) and cand[i] > .3 * cand.max()]; pl_ = [i for i in an_ if MT[i]['image'] is None]; an_ = pl_ or an_; b0 = max(nmd, key=lambda i: cand[i]) if nmd else max(an_, key=lambda i: cand[i]) if an_ else big; main_ = [b0] + [i for i in range(len(MT)) if i != b0 and opaque[i] and np.abs(col[i] - col[b0]).max() < .02 + .1 * col[b0].max() and (i in nmd) and MT[i]['image'] == MT[b0]['image']]
        if not nmd: warn('no material is called paint: took', MT[b0]['name'], f'({cand[b0]:.1f} m2 seen)')
        elif cand[b0] < .45 * cand.max(): warn('paint', MT[b0]['name'], f'shows {cand[b0]:.1f} m2 but', MT[big]['name'], f'{cand[big]:.1f} m2')
    body_ = 'paint'
    if any(MT[i]['image'] is not None and FLAT.get(i, 0) > .13 for i in main_) and 'paint' not in CFG and not CFG.get('no_livery'): body_ = 'livery'; warn('the paint has a picture with many colours: kept as livery; the game cannot recolour it (config: paint / rules by colour)')
    pcol = COL[np.isin(MAT, main_)]; pc = np.average(pcol, axis=0, weights=AREA[np.isin(MAT, main_)]) if len(pcol) else [.3, .3, .3]
    # ---- the cabin: between the windows
    ALP = np.bincount(C, ar * TA, nc) / AREA; blend = np.array([MT[m]['mode'] == 'BLEND' for m in MAT]); gn = np.array([bool(re.search(r'(^|_)wind(ow|shield|screen)?s?(_|\d|\.|$)|glass(?!_surr)', NM[m])) and not re.search('frit|border|rubber', NM[m]) for m in MAT])
    pane = (HI[:, 1] > .75 * Hc) & (MID[:, 1] > .6 * Hc) & (AREA > .02) & (np.array([kind[m] for m in MAT]) != 'glass') & (blend & (ALP < .97) & (VIS > .2) | gn & (COL.max(1) < .3)) & free & ~np.isin(MAT, main_)
    wm = np.array([kind[m] == 'glass' for m in MAT]) & free | pane; win = wm & (HI[:, 1] > .75 * Hc) & (AREA > .004) & (COL[:, 0] < 3 * COL[:, 1] + .1)
    if win.any(): cz0, cz1, cxm = LO[win, 2].min() - .45, HI[win, 2].max() + .1, np.abs(np.r_[LO[win, 0], HI[win, 0]]).max() + .02
    else: cz0, cz1, cxm = -.9, wb / 2 + .5, .75; warn('no windows found')
    if 'cabin' in CFG: cz0, cz1 = CFG['cabin']
    cab = (MID[:, 2] > cz0) & (MID[:, 2] < cz1) & (MID[:, 1] > .2) & (np.abs(MID[:, 0]) < cxm) & (VIS < .35) & (LO[:, 2] > cz0 - .3)
    zf, zr = LO[free, 2].min(), HI[free, 2].max(); why = {}
    def isred(c): return c[0] > .02 and c[0] > 3.5 * c[1] and c[0] > 3.5 * c[2]
    def piece(c):
        m = MAT[c]; mt = MT[m]; n = MN[m]; k = kind[m]; co = COL[c]; mid = MID[c]; lum = co.max(); front = mid[2] < -wb / 2 - .15; rear = mid[2] > wb / 2 + .1; side = abs(mid[0]) > .55
        if re.search('defrost|heater', NM[m]): return 'drop', 'heater lines'
        if pane[c]: return 'window', ''
        if k == 'cut' and blend[c] and ALP[c] < .7 and VIS[c] > .3 and n not in ('badge', 'grille', 'interior', 'plate') and AREA[c] > .004 and (front or rear): return ('taillens' if isred(co) else 'lens'), ''
        if k == 'glass':
            if cab[c] and HI[c, 1] < .9 * Hc and VIS[c] < .12 and AREA[c] < .3: return 'drop', 'glass in the cabin'
            if isred(co) or re.search('red', NM[m]) and not front: return ('taillens' if mid[2] > 0 else 'amberlens'), ''
            if co[0] > .15 and co[0] > 1.6 * co[1] and co[1] > 2 * co[2]: return 'amberlens', ''
            if HI[c, 1] > .75 * Hc and mid[1] > .6 * Hc: return 'window', ''
            if VIS[c] < .02 and not (front or rear): return 'drop', 'hidden glass'
            return 'lens', ''
        if m in main_: return body_, ''
        if n == 'engine': return ('undercarriage', '') if mid[1] < .62 and not (abs(mid[2]) < 0 ) and LO[c, 1] < .45 else ('drop', 'engine') if VIS[c] < .1 else ('black', '')
        if cab[c]:
            if n == 'mirror' and mid[1] > .75 * Hc and AREA[c] < .05: return 'mirror', ''
            return ('decal' if k == 'cut' else 'interior'), ''
        if VIS[c] < .004 and n not in ('lamp', 'mirror', 'interior') and CLS[c] == '':
            return ('undercarriage', '') if mid[1] < .5 or house[c] else ('drop', 'never seen')
        if n == 'interior':
            if VIS[c] < .5 or cz0 < mid[2] < cz1: return ('decal' if k == 'cut' else 'interior'), ''
            return 'trim', ''
        if n == 'mirror':
            return ('mirror', '') if mid[1] > .6 and abs(mid[0]) > .6 and abs(mid[2]) < 1.3 and AREA[c] > .003 else ('chrome', '')
        if n == 'plate': return 'plate', ''
        if n == 'lamp' or n is None and (isred(co) and rear and .4 < mid[1] < .85 * Hc and np.abs(co - pc).max() > .25 * max(pc) and AREA[c] < .4):
            if rear and (isred(co) or re.search('red|tail', NM[m])): return 'taillamp', ''
            if mt['image'] is None and lum > .3 and re.search('reflect|chrom|metal', NM[m]): return 'reflector', ''
            if mt['image'] is None and lum > .45: return 'drl' if mt['metal'] < .5 else 'reflector', ''
            return 'lamp', ''
        if n == 'badge': return 'badge', ''
        if n in ('grille', 'carbon'): return n, ''
        if n == 'chrome': return ('chrome' if lum > .25 and 'black' not in NM[m] else 'glossy'), ''
        if n == 'glossy': return ('glossy' if mt['image'] is None or FLAT.get(m, 0) < .03 else 'trim'), ''
        if n == 'black': return ('black' if lum < .2 or mt['image'] is not None else 'trim'), ''
        if VIS[c] < .05 and mid[1] < .45: return 'undercarriage', ''
        if PAINT.search(NM[m]): return 'paint2', 'painted another colour'
        if k == 'cut': return 'badge', '?'
        if MET[c] > .7 and ROU[c] < .45 and lum > .35 and FLATC(c) < .06: return 'chrome', '?'
        if mt['image'] is not None and FLAT.get(m, 0) > .03: return 'trim', '?'
        if lum < .08: return ('glossy' if mt['rough'] < .25 else 'black'), '?'
        return 'trim', '?'
    def FLATC(c): t = tri_(C, c); return float(np.sqrt(((srgbv(TC[t]) - srgbv(COL[c])) ** 2).mean(1) @ ar[t] / AREA[c]))
    house = np.zeros(nc, bool)                                                    # what lines the wheel housings stays although it hardly shows
    for w_ in WHEELS: q = np.abs(MID - PIV[w_]); house |= (np.hypot(q[:, 1], q[:, 2]) < R[w_[0]] + .22) & (q[:, 0] < .3) & (NODE == '')
    rules = CFG.get('rules', []); hit = np.full(nc, -1)
    for j, r_ in reversed(list(enumerate(rules))): s = rule(r_, MT, P, MAT, PART, MID, COL, (CNT, LO, HI)); hit[s] = j
    for c in range(nc):
        if hit[c] >= 0:
            k = rules[hit[c]].get('class')
            if k:
                if k not in CLASS: raise SystemExit(f'unknown class {k} in rules[{hit[c]}]')
                g = CLASS[k][0] if CLASS[k] else ''; CLS[c] = k
                if NODE[c] and g not in ('wheel', 'caliper', '') and k not in ('badge', 'chrome'): NODE[c] = ''
                if not NODE[c] and g in ('wheel', 'caliper'): w_ = min(WHEELS, key=lambda w_: np.linalg.norm(MID[c] - W[w_]['c'])); NODE[c] = ('Caliper_' if g == 'caliper' else 'Wheel_') + w_
                elif NODE[c] and g == 'caliper': NODE[c] = 'Caliper_' + NODE[c][-2:]
                elif NODE[c] and g == 'wheel': NODE[c] = 'Wheel_' + NODE[c][-2:]
                continue
        if CLS[c]: continue
        k, note = piece(c); CLS[c] = k
        if k == 'drop': dropped[note] = dropped.get(note, 0) + int(CNT[c])
        elif note == '?': LOWC[c] = True; u = unsure.setdefault((int(MAT[c]), k), [0, 0.0]); u[0] += int(CNT[c]); u[1] += float(SEEN[c])
    if not ((CLS == 'mirror') & (np.abs(MID[:, 0]) > .6)).any():
        fz = np.bincount(C, st['fn'][:, 2] * np.sign(np.einsum('td,td->t', st['fn'], N[I].sum(1))), nc) / AREA; ok_ = (np.abs(MID[:, 0]) > .7) & (MID[:, 1] > .5 * Hc) & (MID[:, 1] < .85 * Hc) & (MID[:, 2] > cz0) & (MID[:, 2] < .1) & (AREA > .006) & (AREA < .09) & (fz > .8) & np.isin(CLS, ('trim', 'black', 'glossy', 'chrome', 'badge', 'interior', 'lens', 'window')) & (hit < 0)
        for sd in (-1, 1): q = np.flatnonzero(ok_ & (MID[:, 0] * sd > 0)); CLS[q[np.argsort(-AREA[q])[:1]]] = 'mirror'
        if not (CLS == 'mirror').any(): warn('no mirror glass')
    # what lies behind a lamp's cover is the lamp, whatever its material is called
    nl = np.array([n == 'lamp' for n in MN]); boxes = []; lens_ = np.flatnonzero(np.isin(CLS, ('lens', 'taillens', 'amberlens')) & (np.abs(MID[:, 2]) > wb / 2) & (AREA > .004) & (HI[:, 1] < .8 * Hc) & (hit < 0))
    for c in lens_:
        s_ = 1 if MID[c, 2] > 0 else -1; a, b = LO[c] - .015, HI[c] + .015
        if s_ < 0: b[2] += .1
        else: a[2] -= .1
        for d in np.flatnonzero((LO >= a).all(1) & (HI <= b).all(1) & np.isin(CLS, ('chrome', 'black', 'glossy', 'trim', 'badge', 'paint2', 'grille', 'undercarriage', 'mirror')) & (hit < 0) & (NODE == '')): u_ = unsure.get((int(MAT[d]), CLS[d])); u_ and u_.__setitem__(1, u_[1] - float(SEEN[d])); CLS[d] = ('taillamp' if isred(COL[d]) and s_ > 0 else 'reflector' if CLS[d] in ('chrome', 'mirror') or MT[MAT[d]]['image'] is None and COL[d].min() > .3 else 'lamp')
    if (CLS == 'livery').any() and not (CLS == 'paint').any(): warn('no recolourable paint')
    # ---- the steering wheel: a ring of 15-22 cm in the cabin, leaning
    steer = None; best = 0; cabn = np.isin(CLS, ('interior', 'decal', 'black', 'trim', 'chrome', 'glossy', 'grille', 'steering', 'badge', 'carbon')); ds = HI - LO
    nmw = np.array([bool(re.search(r'steering|steer_?w|_sw_|volant|momo', NM[p['mat']] + '|' + p['name'].split('/')[-1].lower() + p['name'].split('/')[-2].lower() if p['name'].count('/') > 1 else '')) for p in P])
    def rim(q):
        """A steering wheel's rim in a cloud: centre, axis to the driver, radius."""
        c = (q.min(0) + q.max(0)) / 2; sel = q
        for _ in range(12):
            if len(sel) < 12: return None
            a = np.linalg.svd(sel - sel.mean(0), full_matrices=False)[2][2]; a = a if a[2] > 0 else -a; x = np.cross([0, 1, 0], a); nx_ = np.linalg.norm(x)
            if nx_ < .3: return None
            x /= nx_; y = np.cross(a, x); d = np.c_[(q - c) @ x, (q - c) @ y]; o = (d.min(0) + d.max(0)) / 2; c = c + x * o[0] + y * o[1]; rad = np.hypot(*(d - o).T); r = np.percentile(rad, 99.5); sel = q[rad > .88 * r]; c = c + a * ((sel - c) @ a).mean()
        t = np.arctan2((sel - c) @ y, (sel - c) @ x); cov = len(set(((t + np.pi) / (2 * np.pi) * 24).astype(int).clip(0, 23).tolist())); return c, a, float(r), cov, float(np.abs((sel - c) @ a).max()), x, y
    for c in np.flatnonzero(cabn & (np.abs(MID[:, 0]) > .15) & (np.abs(MID[:, 0]) < .55) & (MID[:, 1] > .5) & (MID[:, 1] < 1.5) & (ds[:, 0] > .28) & (ds[:, 0] < .47) & (ds[:, 1] > .2) & (ds[:, 1] < .47) & (ds[:, 2] < .33) & (CNT > 60) & (MID[:, 2] < .6) & (MID[:, 2] > -1.1)):
        q = np.unique(np.round(T[tri_(C, c)].reshape(-1, 3), 4), axis=0); e = rim(q)
        if e is None: continue
        ce, a, r, cov, th, x, y = e
        if not (.15 < r < .225 and cov >= 19 and th < .06 and .25 < a[2] and abs(a[0]) < .15): continue
        sc = cov / 24 + (.5 if nmw[PART[c]] else 0) + min(CNT[c], 4000) / 1e4 - th * 3
        if sc > best: best = sc; steer = dict(c=ce, a=a, r=r, x=x, y=y, piece=c)
    if not steer and not CFG.get('no_steering'):                                  # a rim in many pieces: the ring with the most of its round filled and air just outside
        q = p[(cabn & (ds.max(1) < .75))[C[ww]]].astype(float); q = q[(np.abs(q[:, 0]) > .1) & (np.abs(q[:, 0]) < .65) & (q[:, 1] > .45) & (q[:, 1] < 1.5) & (q[:, 2] > max(cz0 + .3, -1.1)) & (q[:, 2] < .45)]
        def scores(q, x0_, tilt, r_, cy_, cz_, tube=.014):
            # of all middles (cy_, cz_): share of 36 parts of the ring that have something, less what is just outside it.
            a = np.array([0, np.sin(tilt), np.cos(tilt)]); y = np.array([0, np.cos(tilt), -np.sin(tilt)]); X = q[:, 0] - x0_; h = q @ a; v = q @ y; o = []
            for cy in cy_:
                for cz in cz_:
                    dh = h - (cy * a[1] + cz * a[2]); dv = v - (cy * y[1] + cz * y[2]); k = np.abs(dh) < .02; rr = np.hypot(X[k], dv[k]); t = ((np.arctan2(dv[k], X[k]) + np.pi) / (2 * np.pi) * 36).astype(int).clip(0, 35); on = len(np.unique(t[np.abs(rr - r_) < tube])); off_ = len(np.unique(t[(rr > r_ + .024) & (rr < r_ + .06)])); o.append((on - 1.0 * off_, on, cy, cz))
            return max(o)
        for sd in (-1, 1):
            Q = q[q[:, 0] * sd > 0]
            if len(Q) < 300: continue
            Qs = Q[np.random.default_rng(2).permutation(len(Q))[:9000]]; top = max(((*scores(Qs, sd * x0_, np.radians(t_), r_, np.arange(.6, 1.35, .03), np.arange(-.85, .25, .03), .018), sd * x0_, np.radians(t_), r_) for x0_ in (.33, .37, .41) for t_ in (14, 22, 30) for r_ in (.172, .188)), key=lambda e: e[0])
            step = .015
            for _ in range(5):
                _, _, cy, cz, x0_, t_, r_ = top; top = max([top] + [(*scores(Q[:40000], x0_ + a * step, t_ + b * step * 3, r_ + c_ * step * .5, cy + np.array([-1, 0, 1]) * step, cz + np.array([-1, 0, 1]) * step), x0_ + a * step, t_ + b * step * 3, r_ + c_ * step * .5) for a in (-1, 0, 1) for b in (-1, 0, 1) for c_ in (-1, 0, 1)], key=lambda e: e[0]); step *= .7
            sc, on, cy, cz, x0_, t_, r_ = top; log('steering wheel by its ring:', dict(side=sd, score=round(sc, 1), filled=on, x=round(x0_, 3), y=round(float(cy), 3), z=round(float(cz), 3), tilt=round(float(np.degrees(t_))), r=round(r_, 3)))
            if sc > max(best, CFG.get('steering_score', 26)): best = sc; a = np.array([0, np.sin(t_), np.cos(t_)]); steer = dict(c=np.array([x0_, cy, cz]), a=a, r=float(r_ + .013), x=np.array([1.0, 0, 0]), y=np.cross(a, [1.0, 0, 0]), piece=-1)
            else: continue
            d = Q - steer['c']; h = d @ a; rr = np.hypot(d @ steer['x'], d @ steer['y']); e = rim(Q[(np.abs(h) < .024) & (rr > r_ - .02) & (rr < r_ + .022)])           # its middle and lean more exactly
            if e and e[3] >= 20 and np.abs(e[0] - steer['c']).max() < .03 and .15 < e[2] < .23: steer.update(c=e[0], a=e[1], r=e[2], x=e[5], y=e[6])
    if steer:
        for c in np.flatnonzero(cabn & (np.abs(MID - steer['c']).max(1) < steer['r'] + .03)):
            q = T[tri_(C, c)].reshape(-1, 3) - steer['c']; h = q @ steer['a']; r = np.hypot(q @ steer['x'], q @ steer['y'])
            if c == steer['piece'] or r.max() < steer['r'] + .03 and np.quantile(r, .9) < steer['r'] + .02 and h.max() < .07 and np.median(h) > -.07 and (h.min() > -.15 or r.min() < .03): CLS[c] = 'steering'
    elif not CFG.get('no_steering'): warn('no steering wheel found')
    # ---- materials
    os.makedirs(OUT, exist_ok=True); shutil.rmtree(OUT + '/tex', ignore_errors=True); os.makedirs(OUT + '/tex'); letters = [a for a in string.ascii_lowercase] + [a + b for a in 'bcdf' for b in string.ascii_lowercase]; order_, seen_, texf, count = [], {}, {}, {}; none = dict(f='', src='', st=[1, 1, 0, 0]); Mid = np.array([m['i'] for m in MT])
    def texture(i, k):
        im = MT[i]['image']; al = k == 'cut'
        if (im, al) not in texf:
            x = pic(im)[0]; x = x if al else x.convert('RGB'); x.thumbnail((CFG.get('tex_size', 1024),) * 2, Image.LANCZOS); fn = f't{len(texf)}.' + ('png' if al else 'jpg'); x.save(f'{OUT}/tex/{fn}', **({} if al else dict(quality=90))); texf[im, al] = fn
        return dict(f=texf[im, al], src=J['images'][im].get('name', ''), st=[1, 1, 0, 0])
    def mat(c):
        k, m = CLS[c], MAT[c]; r_ = rules[hit[c]] if hit[c] >= 0 else {}; mt = MT[m]; own = CLASS[k][2] is None or 'color' in r_ or k in ('window',)
        usetex = r_.get('tex', bool(CLASS[k][5]) and FLAT.get(m, 0) > .025 and TILE.get(m, 0) < 6 or k == 'plate' or kind[m] == 'cut') and mt['image'] is not None and CLASS[k][0] != 'glass'; key = (k, int(m) if own or usetex else -1, int(hit[c]) if r_ and set(r_) & {'color', 'metal', 'smooth', 'tex', 'alpha', 'name'} else -1)
        if k in ('paint',): key = ('paint', -1, -1)
        if key in seen_: return seen_[key]
        _, name, dc, dm, ds_, _ = CLASS[k]; sel = MAT == m; mean = np.average(COL[sel & (CLS == k)], axis=0, weights=AREA[sel & (CLS == k)]) if (sel & (CLS == k)).any() else mt['color']; colr = r_.get('color', dc if dc is not None else (mt['color'] if usetex else mean)); w_ = sel & (CLS == k); w_ = w_ if w_.any() else sel; me_, ro_ = (float(np.average(x[w_], weights=AREA[w_])) for x in (MET, ROU)); metal = r_.get('metal', dm if dm is not None else .1 if max(mean) < .1 else min(me_, .95)); smooth = r_.get('smooth', ds_ if ds_ is not None else float(np.clip(1 - ro_, .15, .92)))
        if k == 'paint': colr = r_.get('color', CFG.get('color', pc))
        if k == 'tyre' and usetex: colr = mt['color'] if max(mt['color']) > .05 else (1, 1, 1)
        g = CLASS[k][0] == 'glass'; alpha = r_.get('alpha', dict(window=float(np.clip(mt['alpha'] if mt['alpha'] < .97 else .3 if kind[m] == 'glass' else .6, .2, .85)), lens=.05, amberlens=.3, taillens=.75).get(k, 1)); nm_ = r_.get('name') or name
        n = count.get(nm_, 0); count[nm_] = n + 1
        if n or nm_ in ('Interior', 'Rim', 'Hub', 'Badge', 'Caliper', 'Plate', 'Grille', 'Carbon'): nm_ = nm_ + '_' + letters[n]
        kw = '_CLEARCOAT' if k == 'paint' else '_SURFACE_TYPE_TRANSPARENT' if g else '_ALPHATEST_ON' if usetex and kind[m] == 'cut' else ''; seen_[key] = len(order_)
        order_.append(dict(name=f'M_{car}_{nm_}', shader='Universal Render Pipeline/' + ('Complex Lit' if k == 'paint' else 'Lit'), queue=3000 if g else 2000, kw=kw, cls=k, src='paint' if k == 'paint' else mt['name'], p=dict(_BaseMap=texture(m, kind[m]) if usetex else none, _BaseColor=[*srgb(colr), round(alpha, 3)], _Smoothness=round(float(smooth), 3), _Metallic=round(float(metal), 3), _MetallicGlossMap=none, _BumpMap=none, _Surface=1 if g else 0, _Cull=0 if mt['double'] and kind[m] == 'cut' else 2, _ClearCoatMask=1 if k == 'paint' else 0, _ClearCoatSmoothness=.96))); return seen_[key]
    # ---- panes modelled facing the cabin are turned to the outside
    turned_ = 0
    for c in np.flatnonzero((CLS == 'window') | (CLS == 'lens') & (AREA > .004) | (CLS == 'taillens') & (AREA > .004)):
        t = tri_(C, c); g = st['fn'][t]; mm = T[t].mean(1); out_ = mm - np.stack([mm[:, 0] * 0, mm[:, 1] * 0 + .6, mm[:, 2] * .55], 1); dirs = (g * out_).sum(1)
        # a pane with a thickness has both sides already: only single sheets are turned
        if abs(dirs.sum()) > .35 * np.abs(dirs).sum() and dirs.sum() < 0: I[t] = I[t][:, [0, 2, 1]]; g = -g; turned_ += 1
        elif abs(dirs.sum()) <= .35 * np.abs(dirs).sum(): continue
        u_ = np.unique(I[t]); inv_ = np.searchsorted(u_, I[t]); nn = np.zeros((len(u_), 3)); [np.add.at(nn, inv_[:, k], g) for k in range(3)]
        if float((nn * N[u_]).sum()) < 0: s_ = len(V); V = np.concatenate([V, V[u_]]); N = np.concatenate([N, -N[u_]]); U = np.concatenate([U, U[u_]]); I[t] = inv_ + s_
    if turned_: log('panes turned to the outside:', turned_)
    # ---- normals that run round the folds of the panels crumple the reflections: anew where they do
    T = V[I]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fl = np.maximum(np.linalg.norm(fn, axis=1), 1e-30); ang = np.abs(np.einsum('td,tcd->tc', fn / fl[:, None], N[I])).min(1) < np.cos(np.radians(30)); share = {}
    from creases import creases
    for k in ('paint', 'livery', 'paint2', 'glossy', 'window', 'lens', 'taillens'):
        t = np.flatnonzero((CLS == k)[C] & (ar > 1e-12))
        if not len(t): continue
        share[k] = float(ar[t][ang[t]].sum() / ar[t].sum())
        if CFG.get('creases', max(share.get('paint', 0), share.get('livery', 0)) > .03 or share[k] > .03): s_, n_, i_ = creases(V, N, I[t]); I[t] = i_ + len(V); V = np.concatenate([V, V[s_]]); N = np.concatenate([N, n_]); U = np.concatenate([U, U[s_]])
    log('normals more than 30 degrees off the face, share of area:', {k: f'{100 * a:.1f} %' for k, a in share.items()}, '- creases', CFG.get('creases', max(share.get('paint', 0), share.get('livery', 0)) > .03 or 'only where over 3 %'))
    # ---- wheel housings without a liner: the street would show through over the tyres
    LP, LN, LI, lined = [], [], [], {}; solid_ = np.array([CLS[c] not in ('drop', 'window', 'lens', 'taillens', 'amberlens') and not NODE[c] for c in range(nc)])[C[ww]]
    def sheet(rows, nor):
        o = len(LP); w_ = len(rows[0]); LP.extend(a for r_ in rows for a in r_); LN.extend(a for r_ in nor for a in r_)
        for i in range(len(rows) - 1):
            for j in range(w_ - 1):
                a, b, c, d = o + i * w_ + j, o + i * w_ + j + 1, o + (i + 1) * w_ + j, o + (i + 1) * w_ + j + 1
                for t in ((a, b, d), (a, d, c)): q = [np.array(LP[k]) for k in t]; LI.append(t if np.cross(q[1] - q[0], q[2] - q[0]) @ np.array(LN[t[0]]) > 0 else (t[0], t[2], t[1]))
    for w_ in WHEELS:
        s_, Rw, hw = np.sign(PIV[w_][0]), R[w_[0]], W[w_]['hw']; q = p[solid_] - PIV[w_].astype('f4'); xi = q[:, 0] * s_; r = np.hypot(q[:, 1], q[:, 2]); an = np.degrees(np.arctan2(q[:, 1], q[:, 2])); up_ = (an > 25) & (an < 155) & (r > Rw * .97) & (r < Rw + .28)
        ins = up_ & (xi > -hw - .05) & (xi < hw - .05); nb = 6; cell = np.zeros((26, nb), bool); cell[((an[ins] - 25) / 5).astype(int).clip(0, 25), ((xi[ins] + hw + .05) / (2 * hw) * nb).astype(int).clip(0, nb - 1)] = True; lined[w_] = round(float(cell.mean()), 2)
        if not (CFG['liners'] if 'liners' in CFG else lined[w_] < .6): continue
        x0_, x1_ = abs(PIV[w_][0]) - hw - .12, abs(PIV[w_][0]) + hw - .035; near_ = up_ & (xi > -hw - .1) & (xi < hw - .03) & (r > Rw + .01); rr = float(np.clip(np.percentile(r[near_], 1) - .004 if near_.sum() > 20 else 9, Rw + .015, Rw + .066)); an = np.radians(np.linspace(-22, 202, 29)); ringp = lambda r_, x_: [(s_ * x_, PIV[w_][1] + r_ * np.sin(a), PIV[w_][2] + r_ * np.cos(a)) for a in an]
        sheet([ringp(rr, x0_), ringp(rr, (x0_ + x1_) / 2), ringp(rr, x1_)], [[(0, -np.sin(a), -np.cos(a)) for a in an]] * 3); sheet([ringp(.02, x0_), ringp(rr * .6, x0_), ringp(rr, x0_)], [[(s_, 0, 0)] * len(an)] * 3)
    log('wheel housings covered by the file:', lined, '- liners added' if LP else '')
    # ---- write
    PM = np.array([mat(c) if CLS[c] != 'drop' else -1 for c in range(nc)]); path = [NODE[c] if NODE[c] else 'Model/' + CLASS[CLS[c]][0] if CLS[c] != 'drop' else '' for c in range(nc)]; paths = sorted(set(path) - {''}, key=lambda a: (not a.startswith('Wheel_'), a)); PI = np.array([paths.index(a) if a else -1 for a in path]); ok = (PM[C] >= 0) & ~dup & (ar > 1e-12); dropped['doubles'] = int((dup & (PM[C] >= 0)).sum()); gk = PI[C] * 1000 + PM[C]
    blob, off, meshes, rend = [], 0, [], []; f4 = lambda a: a.astype('<f4').tobytes(); total = 0
    for gg in np.unique(gk[ok]):
        pa, m = paths[gg // 1000], int(gg % 1000); s = ok & (gk == gg); use, ix = np.unique(I[s], return_inverse=True); ix = ix.reshape(-1, 3).astype(np.int32); pos, nr, org = V[use], N[use], np.zeros(3)
        if pa[:5] in ('Wheel', 'Calip'): w_ = pa[-2:]; pos = frame(pos, W[w_]); nr = frame(nr + W[w_]['c'], W[w_]); org = PIV[w_]; pos = pos * (R[w_[0]] / W[w_]['R'])
        uv = np.stack([U[use, 0], 1 - U[use, 1]], 1); o = off; b = [f4(pos * [1, 1, -1]), f4(nr * [1, 1, -1]), f4(uv), ix[:, [0, 2, 1]].astype('<i4').tobytes()]; blob += b; sub = o + len(b[0]) + len(b[1]) + len(b[2]); off += sum(map(len, b)); total += len(ix)
        rend.append(dict(path=pa, mesh=len(meshes), mats=[m], m=[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, float(org[0]), float(org[1]), float(-org[2]), 1], en=1, shadow=1)); meshes.append(dict(name=pa.split('/')[-1] + '_' + order_[m]['name'].split('_', 2)[2], off=o, vc=len(pos), n=1, t=0, uv=1, uv1=0, col=0, subs=[[sub, int(ix.size)]]))
    if LP:
        m = next((i for i, x in enumerate(order_) if x['cls'] == 'undercarriage'), None)
        if m is None: m = len(order_); order_.append(dict(name=f'M_{car}_Undercarriage', shader='Universal Render Pipeline/Lit', queue=2000, kw='', cls='undercarriage', src='liners', p=dict(_BaseMap=none, _BaseColor=[*srgb((.015, .015, .015)), 1], _Smoothness=.1, _Metallic=0, _MetallicGlossMap=none, _BumpMap=none, _Surface=0, _Cull=2, _ClearCoatMask=0, _ClearCoatSmoothness=0)))
        li = np.array(LI); b = [f4(np.array(LP) * [1, 1, -1]), f4(np.array(LN, float) * [1, 1, -1]), f4(np.zeros((len(LP), 2))), li[:, [0, 2, 1]].astype('<i4').tobytes()]; blob += b; rend.append(dict(path='Model/liners', mesh=len(meshes), mats=[m], m=[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], en=1, shadow=1)); meshes.append(dict(name='liners', off=off, vc=len(LP), n=1, t=0, uv=1, uv1=0, col=0, subs=[[off + sum(map(len, b[:3])), int(li.size)]])); off += sum(map(len, b))
    X = J.get('asset', {}).get('extras', {}); side = None if not steer else 'left' if steer['c'][0] < 0 else 'right'; vv = V[I[ok & ~np.array([bool(a) for a in NODE])[C]]].reshape(-1, 3); bb = [vv.min(0).round(4).tolist(), vv.max(0).round(4).tolist()]
    wid = {k: round(2 * W[k]['hw'], 3) for k in WHEELS}; info = dict(id=car, name=L[2], file=L[0] + '.glb', scale=round(float(S), 6), length=round(bb[1][2] - bb[0][2], 3), wheelbase=round(float(wb), 4), pivots={k: PIV[k].round(4).tolist() for k in WHEELS}, radius={a: round(float(b), 4) for a, b in R.items()}, tyre_width={a: round(float(np.mean([wid[a + b] for b in 'LR'])), 3) for a in 'FR'}, box=bb, drive=side, cabin=[round(float(cz0), 2), round(float(cz1), 2)], title=X.get('title'), author=X.get('author'), licence=X.get('license'), source=X.get('source'), warnings=WARN)
    json.dump(dict(renderers=rend, meshes=meshes, materials=order_), open(OUT + '/car.json', 'w')); json.dump(dict(ids={}, comps={}, tex={}), open(OUT + '/comps.json', 'w'))
    with gzip.open(OUT + '/mesh.binz', 'wb', 6) as f: f.write(b''.join(blob))
    if steer: json.dump(dict(centre=(steer['c'] * [1, 1, -1]).round(4).tolist(), axis=(steer['a'] * [1, 1, -1]).round(4).tolist(), radius=round(steer['r'], 4), drive=side, parts=[dict(r=i, s=0, runs=[0, meshes[e['mesh']]['subs'][0][1] // 3]) for i, e in enumerate(rend) if e['path'] == 'Model/steering_wheel']), open(OUT + '/steer.json', 'w'))
    elif os.path.exists(OUT + '/steer.json'): os.remove(OUT + '/steer.json')
    # ---- report
    log(f'{car}: {L[2]}; {len(I)} triangles, {nc} pieces, {total} written; scale {S:.5g}, turned {"90 " if turned else ""}{"180" if flip else "0"}; length {info["length"]} width {bb[1][0] - bb[0][0]:.3f} height {bb[1][1]:.3f}; nose votes {vote}')
    log(f'wheelbase {wb:.3f} (real about {BASE.get(car)}), track F {2 * track["F"]:.3f} R {2 * track["R"]:.3f}, tyre radius F {R["F"]:.3f} R {R["R"]:.3f}, width {info["tyre_width"]}, turned back {({k: round(v_, 1) for k, v_ in toe.items() if abs(v_) > 1.2})} camber {({k: round(v_, 1) for k, v_ in camber.items() if abs(v_) > 1.2})}')
    for w_ in WHEELS: log(' ', w_, W[w_]['c'].round(3).tolist(), wheelinfo[w_], 'GUESSED FROM THE OTHER SIDE' if W[w_].get('guess') else '')
    log('steering wheel', None if not steer else (steer['c'].round(3).tolist(), 'axis', steer['a'].round(2).tolist(), 'radius', round(steer['r'], 3), side, 'hand drive'), '| cabin', info['cabin'], '| paint:', [MT[i]['name'] for i in main_]); log('left out:', dropped)
    agg = {}
    for c in range(nc): k_ = (int(MAT[c]), CLS[c]); a = agg.setdefault(k_, [0, 0.0]); a[0] += int(CNT[c]); a[1] += float(SEEN[c])
    log('material -> class (triangles, m2 seen from outside)')
    for i in sorted({k_[0] for k_ in agg}): log(f'  {i:3d} {MT[i]["name"][-44:]:44s} {kind[i]:5s} {"tex" if MT[i]["image"] is not None else "   "} [{", ".join(f"{x:.2f}" for x in np.average(COL[MAT == i], axis=0, weights=AREA[MAT == i]))}]', '; '.join(f'{k_[1]} {a[0]} ({a[1]:.2f})' + (' ?' if (i, k_[1]) in unsure else '') for k_, a in sorted(agg.items(), key=lambda e: -e[1][0]) if k_[0] == i))
    us = sorted(((a[1], MT[i]['name'], k) for (i, k), a in unsure.items() if a[1] > .03), reverse=True)
    if us: warn('guessed:', ', '.join(f'{n} -> {k} ({a:.2f} m2)' for a, n, k in us[:8]))
    tt = {k: int(CNT[CLS == k].sum()) for k in CLASS}; [warn('nothing became', k) for k in ('window', 'tyre', 'rim', 'disc') if not tt.get(k)]
    if not (tt['lamp'] + tt['reflector'] + tt['drl']): warn('no head lamps')
    if not (tt['taillamp'] + tt['taillens']): warn('no tail lamps')
    if side == 'right': log('RIGHT-HAND DRIVE')
    for w_ in WARN: log('WARNING', w_)
    info['warnings'] = WARN; json.dump(info, open(OUT + '/info.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); log(f'{len(order_)} materials, {len(texf)} pictures, {os.path.getsize(OUT + "/mesh.binz") / 1e6:.1f} MB, {time.time() - T00:.0f} s')
    os.makedirs(HERE + '/../../../shots/imports', exist_ok=True); open(f'{HERE}/../../../shots/imports/{car}.report.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
def tri_(C, c): return np.flatnonzero(C == c)
def rule(r, MT, P, MAT, PART, MID, COL, more):
    """Which pieces (or triangles) a rule of the config means."""
    s = np.ones(len(MAT), bool)
    if 'mat' in r: ms = [m['i'] for m in MT if any(str(m['i']) == str(x) if str(x).isdigit() else re.search(x, m['name'], re.I) for x in np.atleast_1d(r['mat']))]; s &= np.isin(MAT, ms)
    if 'part' in r: s &= np.array([bool(re.search(r['part'], p['name'], re.I)) for p in P])[PART]
    if 'box' in r: a, b = np.array(r['box'], float); q = MID.copy(); q[:, 0] = abs(q[:, 0]) if r.get('mirror', True) else q[:, 0]; s &= ((q >= a) & (q <= b)).all(1)
    if 'near' in r: c = np.array(r['near'][:3]); s &= np.abs(srgbv(COL) - c).max(1) < (r['near'][3] if len(r['near']) > 3 else .08)
    if 'tris' in r and more is not None: s &= (more[0] >= r['tris'][0]) & (more[0] <= r['tris'][1])
    return s
def srgbv(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def report_fail(car, box, S):
    log(f'{car}: FAILED, wheels not found; box {np.round(box, 2).tolist()} scale {S:.5g}'); [log('WARNING', w_) for w_ in WARN]; os.makedirs(HERE + '/../../../shots/imports', exist_ok=True); open(f'{HERE}/../../../shots/imports/{car}.report.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + '\n'); sys.exit(3)
if __name__ == '__main__': main()

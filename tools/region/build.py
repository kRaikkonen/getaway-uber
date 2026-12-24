"""PROTOTYPE of the wider map's road net: freeways, main roads and the mountain roads round the present city, with heights.
Reads only what is on the disk (nothing is downloaded), writes tools/region/out/region_proto.json and shots/region/region_top.png.
    D:/rally/geo/.venv/Scripts/python.exe -X utf8 tools/region/build.py
src of an edge: 'osm' = OpenStreetMap way; 'traced' = drawn by eye on the 2.5 m NAIP photo (about +-10 m, lanes estimated), because no OSM extract on the
disk holds I-15, SR-201, I-215, I-80 west of x 9231 or the last 2.6 km of Foothill Drive. Traced lines are to be replaced by OSM after a download."""
import json, math, os, sys, collections
import numpy as np, rasterio
from rasterio.windows import Window
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
ROOT = 'D:/rally/Getaway'; sys.path.insert(0, ROOT + '/tools/city')
import layout as Y                                                             # the city's own projection (read only)
GEO = 'D:/rally/geodata/'; BASE = json.load(open(ROOT + '/public/city/city.json', encoding='utf8'))['base']
BOX = (-5550., -6500., 16500., 7500.)                                          # x0, z0, x1, z1 of the prototype
CITY = json.load(open(ROOT + '/public/city/city.json', encoding='utf8')); B = CITY['bounds']

# ------------------------------------------------------------------ heights
far = rasterio.open(GEO + 'utah/far/far_8m.tif'); FH = far.read(1); FT = far.transform
def dem(x, z):
    """Metres over the city's y = 0, bare earth, 8 m grid (USGS 3DEP)."""
    e, n = Y.to_utm(np.asarray(x), np.asarray(z)); c = (e - FT.c) / FT.a - .5; r = (n - FT.f) / FT.e - .5
    return ndi.map_coordinates(FH, [np.atleast_1d(r), np.atleast_1d(c)], order=1, mode='nearest') - BASE

def resample(p, step=10.):
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; keep = np.r_[True, np.diff(s) > 1e-6]; p, s = p[keep], s[keep]
    n = max(1, int(round(s[-1] / step))); t = np.linspace(0, s[-1], n + 1); return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], t
def spline(p):
    """A smooth line through traced points."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T) ** .5)]; t = np.linspace(0, s[-1], 40 * len(p)); return np.c_[CubicSpline(s, p[:, 0])(t), CubicSpline(s, p[:, 1])(t)]
def profile(p, t, freeway, bridge):
    """Road height: bare earth, dips under bridges closed (the elevation model has no decks), then smoothed."""
    y = dem(p[:, 0], p[:, 1]); d = t[1] - t[0] if len(t) > 1 else 10.
    if bridge and len(y) > 2: return np.interp(t, [t[0], t[-1]], [y[0], y[-1]])
    if freeway:
        k = max(3, int(160 / d) | 1)
        if len(y) > k: y = ndi.grey_closing(np.pad(y, k, mode='edge'), k)[k:-k]
    s = (60 if freeway else 18) / d
    return ndi.gaussian_filter1d(y, s, mode='nearest') if len(y) > 3 else y

# ------------------------------------------------------------------ OSM on the disk
KEEP = {'motorway', 'motorway_link', 'trunk', 'trunk_link', 'primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link'}
NAMES = {'Emigration Canyon Road', 'Sunnyside Avenue', 'Foothill Drive'}
WIDTH = {'motorway': 3.7, 'motorway_link': 4.6, 'trunk': 3.6, 'primary': 3.6, 'secondary': 3.6, 'tertiary': 3.6}
def osm():
    W = {}
    for f in ('utah/osm/osm_utah.json', 'slc/osm/street.json', 'slc/osm_east/street.json', 'slc/osm_south/street.json'):
        for e in json.load(open(GEO + f, encoding='utf8'))['elements']:
            t = e.get('tags', {})
            if e['type'] == 'way' and t.get('highway') in KEEP: W[e['id']] = e
    return W
def inside(x, z, m=0): return B['x0'] - m < x < B['x1'] + m and B['z0'] - m < z < B['z1'] + m

# ------------------------------------------------------------------ traced on the photo (x, z in the city's metres)
T = {
 'I-15': dict(kind='motorway', lanes=5, half=16, p=[(-3980,-6500),(-4100,-6000),(-4500,-5500),(-4550,-5000),(-4300,-4300),(-4000,-3500),(-3750,-2900),(-3450,-2100),(-3412,-1875),(-3417,-1500),(-3420,-1000),(-3487,-625),(-3600,-325),(-3725,0),(-3762,200),(-3712,475),(-3612,725),(-3512,975),(-3437,1300),(-3350,1575),(-3150,1775),(-2975,1962),(-2875,2175),(-2845,2375),(-2875,2700),(-2912,3000),(-2920,3400),(-2905,3750),(-2892,4000),(-2892,4250),(-2912,4500),(-2912,4750),(-2930,5000),(-2920,5500),(-2900,6000),(-2870,6500),(-2770,7000),(-2650,7500)]),
 'I-80': dict(kind='motorway', lanes=4, half=13, p=[(-2905,4830),(-2800,5025),(-2500,5100),(-2000,5092),(-1500,5092),(-1000,5100),(-500,5100),(-300,5080),(-100,5037),(100,4995),(300,4962),(500,4967),(900,4962),(1400,4957),(1650,4945),(1950,4962),(2200,5000),(2400,5062),(2650,5120),(2850,5187),(3025,5262),(3200,5362),(3400,5450),(3600,5525),(3800,5605),(4000,5675),(4290,5735),(4500,5660),(4740,5570),(5100,5585),(5400,5630),(5640,5735),(5880,5840),(6120,5900),(6300,5880),(6550,5807),(6750,5770),(6925,5662),(7150,5487),(7237,5325),(7275,5150),(7375,5012),(7600,4900),(7825,4737),(8025,4575),(8150,4462),(8300,4312),(8500,4225),(8625,4100),(8800,3955),(9000,3880),(9231,3790)]),
 'I-80 (west)': dict(kind='motorway', lanes=3, half=11, p=[(-5500,-180),(-5000,-62),(-4500,-55),(-4000,-38),(-3800,20),(-3745,140)]),
 'SR-201': dict(kind='motorway', lanes=3, half=11, p=[(-5500,4430),(-5000,4412),(-4500,4412),(-4000,4425),(-3500,4387),(-3150,4412),(-2912,4500)]),
 'I-215': dict(kind='motorway', lanes=3, half=11, p=[(5400,5630),(5490,5780),(5700,5885),(5880,6005),(6090,6215),(6225,6380),(6300,6590),(6315,6800),(6300,7130),(6270,7500)]),
 'Foothill Drive': dict(kind='primary', lanes=4, half=0, w=22, p=[(4148,3347),(4335,3590),(4500,3950),(4665,4280),(4800,4550),(4980,4820),(5070,5030),(5220,5360),(5400,5630)]),
 '500 South ramp to I-15': dict(kind='motorway_link', lanes=2, half=0, w=10, one=1, p=[(-2020,636),(-2500,628),(-3000,618),(-3250,625),(-3375,687),(-3525,825),(-3512,975)]),
 'I-15 ramp to 600 South': dict(kind='motorway_link', lanes=2, half=0, w=10, one=1, p=[(-3612,725),(-3562,850),(-3300,872),(-3000,875),(-2500,876),(-2020,878)]),
}

def main():
    E = []; W = osm(); lost = 0
    for e in W.values():
        t = e['tags']; g = np.array([Y_world(q['lon'], q['lat']) for q in e['geometry'] if q]);
        if len(g) < 2: continue
        # one piece per stretch that lies in the box and outside the present city
        ok = (g[:, 0] > BOX[0]) & (g[:, 0] < BOX[2]) & (g[:, 1] > BOX[1]) & (g[:, 1] < BOX[3]) & ~((g[:, 0] > B['x0']) & (g[:, 0] < B['x1']) & (g[:, 1] > B['z0']) & (g[:, 1] < B['z1']))
        if ok.sum() < 2: lost += 1; continue
        cut = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); h = t['highway']; lanes = int(''.join(c for c in t.get('lanes', '').split(';')[0] if c.isdigit()) or (2 if h != 'motorway' else 3)); one = t.get('oneway') in ('yes', '1', 'true') or h.startswith('motorway')
        for a, b in zip(cut[::2], cut[1::2]):
            if b - a < 2: continue
            w = lanes * WIDTH.get(h.replace('_link', '') if h != 'motorway_link' else h, 3.6) + (5.5 if h == 'motorway' else 1.5)
            p = g[a:b]; p = p[::-1] if t.get('oneway') == '-1' else p; E.append(dict(n=t.get('name') or t.get('ref') or '', ref=t.get('ref', ''), t=h, l=lanes, o=int(one), w=round(w, 1), br=int(t.get('bridge', 'no') != 'no'), lv=int(t.get('layer', '0') or 0), src='osm', way=e['id'], p=p))
    for n, d in T.items():
        c = spline(d['p']); c, _ = resample(c, 20.); tx = np.gradient(c, axis=0); tx /= np.hypot(*tx.T)[:, None]; right = np.c_[-tx[:, 1], tx[:, 0]]
        if d['half']:
            w = d['lanes'] * 3.7 + 5.5
            for s in (1, -1): q = c + right * d['half'] * s; E.append(dict(n=n.split(' (')[0], ref=n.split(' (')[0], t=d['kind'], l=d['lanes'], o=1, w=round(w, 1), br=0, lv=0, src='traced', p=q if s > 0 else q[::-1]))
        else: E.append(dict(n=n, ref='', t=d['kind'], l=d['lanes'], o=int(d.get('one', 0)), w=d['w'], br=0, lv=0, src='traced', p=c))
    # cut OSM lines where they meet: shared points become nodes
    use = collections.Counter(); key = lambda q: (round(q[0], 1), round(q[1], 1))
    for e in E:
        for i, q in enumerate(e['p']): use[key(q)] += 2 if i in (0, len(e['p']) - 1) else 1
    nodes, idx, edges = [], {}, []
    def node(q):
        k = key(q)
        if k not in idx: idx[k] = len(nodes); nodes.append([round(q[0], 2), 0., round(q[1], 2)])
        return idx[k]
    for e in E:
        p = e['p']; cuts = [i for i, q in enumerate(p) if i in (0, len(p) - 1) or (e['src'] == 'osm' and use[key(q)] > 1)]
        for a, b in zip(cuts, cuts[1:]):
            q, t = resample(p[a:b + 1], 10.)
            if t[-1] < .5: continue
            fw = e['t'].startswith('motorway'); y = profile(q, t, fw, e['br']); edges.append(dict(a=node(p[a]), b=node(p[b]), n=e['n'], ref=e['ref'], t=e['t'], l=e['l'], o=e['o'], w=e['w'], br=e['br'], lv=e['lv'], src=e['src'], len=float(t[-1]), p=q, y=y))
    # one height a node
    acc = collections.defaultdict(list)
    for e in edges: acc[e['a']].append(e['y'][0]); acc[e['b']].append(e['y'][-1])
    for k, v in acc.items(): nodes[k][1] = round(float(np.mean(v)), 2)
    for e in edges:
        da, db = nodes[e['a']][1] - e['y'][0], nodes[e['b']][1] - e['y'][-1]; s = np.linspace(0, e['len'], len(e['y'])); r = 60.; e['y'] = e['y'] + da * np.clip(1 - s / r, 0, 1) + db * np.clip(1 - (e['len'] - s) / r, 0, 1)
    os.makedirs(ROOT + '/tools/region/out', exist_ok=True)
    out = dict(format='region-proto-1', note='prototype; src traced = by eye on the 2.5 m NAIP photo, +-10 m, lanes estimated', base=BASE, box=BOX, city=B, nodes=nodes,
               edges=[dict(a=e['a'], b=e['b'], n=e['n'], ref=e['ref'], t=e['t'], l=e['l'], o=e['o'], w=e['w'], br=e['br'], lv=e['lv'], src=e['src'], p=[round(float(v), 1) for q, h in zip(e['p'], e['y']) for v in (q[0], h, q[1])]) for e in edges],
               credits=['© OpenStreetMap contributors (ODbL)', 'USGS 3DEP elevation (public domain)', 'USDA NAIP aerial photo (public domain)'])
    f = ROOT + '/tools/region/out/region_proto.json'; json.dump(out, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    import gzip; raw = open(f, 'rb').read(); print('nodes', len(nodes), 'edges', len(edges), 'json', len(raw), 'gz', len(gzip.compress(raw, 9)))
    tot = collections.defaultdict(lambda: [0., 0., 9e9, -9e9])
    for e in edges:
        k = (e['ref'] or e['n'] or e['t'], e['src']); g = np.abs(np.diff(e['y'])) / max(e['len'] / max(len(e['y']) - 1, 1), 1e-6); b = tot[k]; b[0] += e['len']; b[1] = max(b[1], float(g.max()) if len(g) else 0); b[2] = min(b[2], float(e['y'].min())); b[3] = max(b[3], float(e['y'].max()))
    for k, b in sorted(tot.items(), key=lambda a: -a[1][0])[:26]: print(f'{k[0][:34]:34} {k[1]:6} {b[0]:8.0f} m of carriageway, steepest {b[1]*100:4.1f} %, y {b[2]:4.0f}..{b[3]:4.0f}')
    print('sum km', round(sum(e['len'] for e in edges) / 1000, 1)); picture(edges, nodes)

def Y_world(lon, lat): return (lon - Y.LON0) * Y.MLON, -(lat - Y.LAT0) * Y.MLAT

def picture(edges, nodes):
    s = 10.; w, h = int((BOX[2] - BOX[0]) / s), int((BOX[3] - BOX[1]) / s); X, Z = np.meshgrid(BOX[0] + (np.arange(w) + .5) * s, BOX[1] + (np.arange(h) + .5) * s)
    y = dem(X.ravel(), Z.ravel()).reshape(h, w); gy, gx = np.gradient(y, s); sh = np.clip((.55 - gx * .9 - gy * .9) / np.sqrt(1 + gx * gx + gy * gy), .08, 1); base = np.stack([sh * 205 + 25, sh * 200 + 27, sh * 190 + 30], -1)
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); P = lambda x, z: ((x - BOX[0]) / s, (z - BOX[1]) / s)
    d.rectangle([*P(B['x0'], B['z0']), *P(B['x1'], B['z1'])], outline=(20, 60, 200), width=3)
    for e in CITY['graph']['edges']: d.line([P(*e['p'][i:i + 2]) for i in range(0, len(e['p']), 2)], fill=(60, 90, 200), width=1)
    for e in sorted(edges, key=lambda e: e['t'].startswith('motorway')):
        c = (215, 25, 25) if e['t'].startswith('motorway') else (225, 120, 10) if e['n'] in ('Emigration Canyon Road', 'Sunnyside Avenue', 'Foothill Drive') or e['ref'] in ('SR 65', 'SR 186') else (90, 90, 90)
        if e['src'] == 'traced': c = (200, 0, 170) if e['t'].startswith('motorway') else (225, 0, 130)
        d.line([P(*q) for q in e['p']], fill=c, width=3 if e['t'] == 'motorway' else 2)
    r = np.load(RALLY) if (RALLY := next((p for p in [ROOT + '/tools/region/out/rally.npy'] if os.path.exists(p)), None)) else None
    if r is not None: d.line([P(q[0], q[2]) for q in r[::20] if BOX[0] < q[0] < BOX[2]], fill=(0, 130, 60), width=2)
    try: f = ImageFont.truetype('arial.ttf', 22)
    except OSError: f = ImageFont.load_default()
    for t, x, z in [('PRESENT CITY', 300, 60), ('I-15', -3300, 3000), ('I-80', -200, 5150), ('SR-201', -5400, 4520), ('I-215', 6400, 6900), ('Foothill Dr', 3500, 2600), ('Emigration Canyon Rd', 6300, -500), ('SR-65', 14400, -900), ('I-80 Parleys Canyon', 9600, 4000), ('Little Mountain', 12200, -900)]: d.text(P(x, z), t, fill=(0, 0, 0), font=f, stroke_width=3, stroke_fill=(255, 255, 255))
    for i, (t, c) in enumerate([('OpenStreetMap on disk: freeway', (215, 25, 25)), ('OpenStreetMap on disk: Foothill, Sunnyside, Emigration, SR-65', (225, 120, 10)), ('OpenStreetMap on disk: other main roads', (90, 90, 90)), ('traced by eye on the NAIP photo (no OSM on disk)', (200, 0, 170)), ('stage of the rally game', (0, 130, 60)), ('present city', (60, 90, 200))]): d.rectangle([20, h - 210 + i * 30, 60, h - 195 + i * 30], fill=c); d.text((70, h - 215 + i * 30), t, fill=(0, 0, 0), font=f, stroke_width=3, stroke_fill=(255, 255, 255))
    for k in range(0, 6): d.line([P(9000 + k * 1000, 7200), P(9000 + k * 1000 + 1000, 7200)], fill=(0, 0, 0) if k % 2 else (255, 255, 255), width=6)
    d.text(P(9000, 6900), '0 to 6 km', fill=(0, 0, 0), font=f, stroke_width=3, stroke_fill=(255, 255, 255)); os.makedirs(ROOT + '/shots/region', exist_ok=True); im.save(ROOT + '/shots/region/region_top.png'); print('picture', im.size)
if __name__ == '__main__': main()

# The evidence in the city's frame (x east, z south, metres from lat 40.7642 lon -111.87): lidar surface and ground at 0.5 m, aerial photo at 0.4 m, OSM outlines.
#   python evidence.py cache | plan <x0> <z0> <x1> <z1> <out.png> [px per m] | near <x> <z> [r]
import sys, os, json, glob
import numpy as np
from scipy import ndimage as ndi
from pyproj import Transformer
G = 'D:/rally/geodata/slc/'; C = os.path.dirname(os.path.abspath(__file__)) + '/.cache_wide/'   # the wide map; the arrays of .cache end at x 2240 and stadium.py still reads them
LAT0, LON0, MLAT, MLON = 40.7642, -111.87, 111052., 84313.74365909823
X0, Z0, X1, Z1 = -2140., -960., 4300., 1000.
UTM = Transformer.from_crs(4326, 6341, always_xy=True)
BASE = 1291.

def cache():
    import rasterio
    from rasterio.windows import from_bounds
    x = np.arange(X0 + .25, X1, .5); z = np.arange(Z0 + .25, Z1, .5)
    for kind in ('dsm', 'dem'):
        out = np.full((len(z), len(x)), np.nan, np.float32); tiles = [rasterio.open(f) for f in glob.glob(G + f'lidar*/{kind}_*.tif')]
        if kind == 'dsm': print(tiles[0].crs, tiles[0].res, tiles[0].bounds)
        for j in range(0, len(z), 400):
            XX, ZZ = np.meshgrid(x, z[j:j + 400]); e, n = UTM.transform(LON0 + XX / MLON, LAT0 - ZZ / MLAT); r = np.full(XX.shape, np.nan, np.float32)
            for t in tiles:
                b = t.bounds; m = (e >= b.left) & (e < b.right) & (n > b.bottom) & (n <= b.top)
                if not m.any(): continue
                if not hasattr(t, 'arr'): TA[t.name] = TA.get(t.name) if t.name in TA else t.read(1)
                a = TA[t.name]; T = t.transform; c = ((e[m] - T.c) / T.a - .5); q = ((n[m] - T.f) / T.e - .5)
                r[m] = a[np.clip(np.round(q).astype(int), 0, a.shape[0] - 1), np.clip(np.round(c).astype(int), 0, a.shape[1] - 1)]
            out[j:j + 400] = r
        out[out < 100] = np.nan
        np.save(C + kind + '.npy', out); print(kind, out.shape, np.nanmin(out), np.nanmax(out), np.isnan(out).mean()); TA.clear()
    from PIL import Image
    x = np.arange(X0 + .2, X1, .4); z = np.arange(Z0 + .2, Z1, .4); out = np.zeros((len(z), len(x), 3), np.uint8)
    im = [(np.asarray(Image.open(f[:-5]).convert('RGB')), json.load(open(f))['bbox']) for f in glob.glob(G + 'naip*/*.json')]
    for j in range(0, len(z), 400):
        XX, ZZ = np.meshgrid(x, z[j:j + 400]); e, n = UTM.transform(LON0 + XX / MLON, LAT0 - ZZ / MLAT); r = out[j:j + 400]
        for a, b in im:
            m = (e >= b[0]) & (e < b[2]) & (n >= b[1]) & (n < b[3])
            if m.any(): r[m] = a[np.clip(((b[3] - n[m]) / (b[3] - b[1]) * a.shape[0]).astype(int), 0, a.shape[0] - 1), np.clip(((e[m] - b[0]) / (b[2] - b[0]) * a.shape[1]).astype(int), 0, a.shape[1] - 1)]
    np.save(C + 'naip.npy', out)
    O = []
    seen = set()
    for q in [q for d in ('osm', 'osm_east', 'osm_south') if os.path.exists(G + d + '/buildings.json') for q in json.load(open(G + d + '/buildings.json', encoding='utf8'))['elements']]:
        if (q['type'], q['id']) in seen: continue
        seen.add((q['type'], q['id']))
        rings = [q['geometry']] if q['type'] == 'way' and 'geometry' in q else [m['geometry'] for m in q.get('members', []) if m.get('role') in ('outer', '') and 'geometry' in m]
        for g in rings: O.append(dict(id=q['id'], t=q.get('tags', {}), p=[[round((p['lon'] - LON0) * MLON, 2), round(-(p['lat'] - LAT0) * MLAT, 2)] for p in g]))
    json.dump(O, open(C + 'osm.json', 'w', encoding='utf8')); print(len(O), 'outlines')
TA = {}
_m = {}
def arr(k):
    if k not in _m: _m[k] = np.load(C + k + '.npy', mmap_mode='r')
    return _m[k]
def osm():
    if 'osm' not in _m: _m['osm'] = json.load(open(C + 'osm.json', encoding='utf8'))
    return _m['osm']
def grid(k, x0, z0, x1, z1):
    i0, i1, j0, j1 = [int(round(v)) for v in ((x0 - X0) * 2, (x1 - X0) * 2, (z0 - Z0) * 2, (z1 - Z0) * 2)]; return np.array(arr(k)[j0:j1, i0:i1])
def at(k, x, z):
    a = arr(k); return a[np.clip(((np.asarray(z) - Z0) * 2).astype(int), 0, a.shape[0] - 1), np.clip(((np.asarray(x) - X0) * 2).astype(int), 0, a.shape[1] - 1)]
def ground(x, z): return float(at('dem', x, z))

def plan(x0, z0, x1, z1, out, k=4.):
    """Two pictures side by side: heights above the ground (hill shading, colour by height, numbers) and the aerial photo; outlines and a 10 m scale."""
    from PIL import Image, ImageDraw, ImageFont
    from matplotlib import colormaps
    d = grid('dsm', x0, z0, x1, z1); g = grid('dem', x0, z0, x1, z1); g0 = float(np.nanmedian(g)); h = np.nan_to_num(d - g0); W, H = int((x1 - x0) * k), int((z1 - z0) * k)
    gy, gx = np.gradient(h, .5); s = np.clip(.65 + (-gx * .35 - gy * .35) / np.sqrt(1 + gx * gx + gy * gy), .25, 1.15); top = np.percentile(h, 99.9)
    c = colormaps['turbo'](np.clip(h / max(top, 1), 0, 1))[..., :3] * s[..., None]; A = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((W, H), 0)
    n = arr('naip'); i0, i1, j0, j1 = [int((v) / .4) for v in (x0 - X0, x1 - X0, z0 - Z0, z1 - Z0)]; Bm = Image.fromarray(np.array(n[j0:j1, i0:i1])).resize((W, H), 3)
    im = Image.new('RGB', (W * 2 + 8, H + 14)); im.paste(A, (0, 14)); im.paste(Bm, (W + 8, 14)); dr = ImageDraw.Draw(im); f = ImageFont.truetype('arial.ttf', 11)
    T = lambda p, o: (o + (p[0] - x0) * k, 14 + (p[1] - z0) * k)
    for b in osm():
        P = b['p']
        if max(p[0] for p in P) < x0 or min(p[0] for p in P) > x1 or max(p[1] for p in P) < z0 or min(p[1] for p in P) > z1: continue
        for o in (0, W + 8):
            if o == 0 or 1: dr.line([T(p, o) for p in P], fill=(255, 255, 255) if o == 0 else (255, 255, 0), width=1)
    st = 48 / k
    for zz in np.arange(z0 + st / 2, z1, st * .6):
        for xx in np.arange(x0 + st / 2, x1, st):
            v = h[min(int((zz - z0) * 2), h.shape[0] - 1), min(int((xx - x0) * 2), h.shape[1] - 1)]
            if v > 2: dr.text(T((xx, zz), 0), f'{v:.1f}', fill=(255, 255, 255), font=f, anchor='mm', stroke_width=1, stroke_fill=(0, 0, 0))
    for o in (0, W + 8):
        for xx in np.arange(np.ceil(x0 / 10) * 10, x1, 10): dr.line([T((xx, z0), o), (T((xx, z0), o)[0], 18)], fill=(255, 0, 0)); (xx % 20 == 0) and dr.text((T((xx, 0), o)[0], 6), str(int(xx)), fill=(255, 160, 160), font=f, anchor='mm')
        for zz in np.arange(np.ceil(z0 / 10) * 10, z1, 10): dr.line([T((x0, zz), o), (o + 5, T((x0, zz), o)[1])], fill=(255, 0, 0)); (zz % 20 == 0) and dr.text((o + 6, T((0, zz), o)[1]), str(int(zz)), fill=(255, 160, 160), font=f, anchor='lm')
    im.save(out); print('ground', round(g0, 1), 'top', round(float(np.nanmax(h)), 1), im.size)
def near(x, z, r=60):
    from shapely.geometry import Polygon, Point
    for b in osm():
        if len(b['p']) < 4: continue
        q = Polygon(b['p']).buffer(0)
        if q.distance(Point(x, z)) < r and q.area > 60:
            c = q.centroid; d = at('dsm', *np.array([[p.x, p.y] for p in [c]]).T)[0] - ground(c.x, c.y); print(b['id'], [round(v) for v in q.bounds], 'A', round(q.area), 'h@c', round(float(d), 1), {k: v for k, v in b['t'].items() if not k.startswith(('addr', 'brand', 'contact', 'opening', 'phone', 'website', 'wiki', 'name:', 'operator', 'ref', 'source', 'internet', 'email', 'check', 'payment', 'gnis'))})
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'cache': cache()
    elif a[0] == 'plan': plan(*map(float, a[1:5]), a[5], *map(float, a[6:7]))
    elif a[0] == 'near': near(*map(float, a[1:]))

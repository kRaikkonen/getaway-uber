# The surveys in the city's own frame: lidar surface and ground (0.5 m), aerial photo (0.5 m), and the full OSM extract.
import numpy as np, json, glob, os, math
from PIL import Image
from scipy import ndimage as ndi
from pyproj import Transformer
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union, polygonize
import layout as Y
from layout import F
from area import CACHE, EAST
G = 'D:/rally/geodata/slc/'; C = CACHE; os.makedirs(C, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
W5, H5 = Y.W1 * 2, Y.H1 * 2                                     # 0.5 m cells over the baked fields
_u = Transformer.from_crs(4326, 6341, always_xy=True)
def lonlat(x, z): return Y.LON0 + np.asarray(x) / Y.MLON, Y.LAT0 - np.asarray(z) / Y.MLAT
def world(lon, lat): return (np.asarray(lon) - Y.LON0) * Y.MLON, -(np.asarray(lat) - Y.LAT0) * Y.MLAT
def utm(x, z): return _u.transform(*lonlat(x, z))

def axes(step=.5):
    n, m = int(round((F['x1'] - F['x0']) / step)), int(round((F['z1'] - F['z0']) / step)); return F['x0'] + (np.arange(n) + .5) * step, F['z0'] + (np.arange(m) + .5) * step
def en_grid(step=.5):
    """Easting and northing of every cell (the mapping is so close to affine that a coarse grid interpolates to a millimetre)."""
    x, z = axes(step); cx = np.linspace(x[0], x[-1], 40); cz = np.linspace(z[0], z[-1], 20); E, N = utm(*np.meshgrid(cx, cz)); fx = (x - cx[0]) / (cx[1] - cx[0]); fz = (z - cz[0]) / (cz[1] - cz[0]); zz, xx = np.meshgrid(fz, fx, indexing='ij')
    f = lambda a: ndi.map_coordinates(a, [zz, xx], order=1, mode='nearest', prefilter=False); return f(E), f(N)

def big(kind):
    """All tiles in one array, 0.5 m, northing 4514000 down, easting 424000 on."""
    import rasterio
    big = np.full((4000, 14000 if EAST else 10000), np.nan, np.float32)
    for f in glob.glob(f'{G}lidar/{kind}_*.tif') + (glob.glob(f'{G}lidar_east/{kind}_*.tif') if EAST else []):
        k = os.path.basename(f)[len(kind) + 1:-4]; e, n = int(k[:2]), int(k[2:]); a = rasterio.open(f).read(1); a = np.where(a < -1000, np.nan, a); r, c = (4513 - 4500 - n) * 2000, (e - 24) * 2000; big[r:r + 2000, c:c + 2000] = a
    return big

def lidar(kind):
    p = f'{C}{kind}.npy'
    if os.path.exists(p): return np.load(p, mmap_mode='r')
    big = globals()['big'](kind)
    m = np.isnan(big); print(kind, 'holes', m.mean())
    if m.any(): i = ndi.distance_transform_edt(m, return_distances=False, return_indices=True); big = big[tuple(i)]
    E, N = en_grid(); out = ndi.map_coordinates(big, [(4514000 - N) * 2 - .5, (E - 424000) * 2 - .5], order=1 if kind == 'dem' else 0, mode='nearest').astype(np.float32); np.save(p, out); return out

def aerial():
    p = C + 'naip.npy'
    if os.path.exists(p): return np.load(p, mmap_mode='r')
    E, N = en_grid(); out = np.zeros((H5, W5, 3), np.uint8)
    for f in glob.glob(G + 'naip/n_*.json') + (glob.glob(G + 'naip_east/n_*.json') if EAST else []):
        j = json.load(open(f)); e0, n0, e1, n1 = j['bbox']; a = np.asarray(Image.open(f[:-5]).convert('RGB')); h, w = a.shape[:2]; m = (E >= e0) & (E < e1) & (N >= n0) & (N < n1)
        r, c = (n1 - N[m]) / (n1 - n0) * h - .5, (E[m] - e0) / (e1 - e0) * w - .5; out[m] = np.stack([ndi.map_coordinates(a[..., k].astype(np.float32), [r, c], order=1, mode='nearest') for k in range(3)], -1).clip(0, 255).astype(np.uint8)
    m = ~out.any(-1)
    if m.any(): out = out[tuple(ndi.distance_transform_edt(m, return_distances=False, return_indices=True))]; print('photo ends before the field; carried on over', round(float(m.mean()), 4))
    np.save(p, out); return out

# ------------------------------------------------------------------ OSM
def elements(name):
    E = json.load(open(f'{G}osm/{name}.json', encoding='utf8'))['elements']
    have = {(e['type'], e['id']) for e in E}
    for d in ('osm_south', 'osm_east') if EAST else ():
        for n in ('buildings', 'places', 'street', 'land') if name == 'slc' else (name,):      # slc.json is all four in one; the later extracts have no such file
            if os.path.exists(f'{G}{d}/{n}.json'): new = [e for e in json.load(open(f'{G}{d}/{n}.json', encoding='utf8'))['elements'] if (e['type'], e['id']) not in have]; E += new; have |= {(e['type'], e['id']) for e in new}
    return E
def line(e): g = e.get('geometry') or []; a = np.array([world(p['lon'], p['lat']) for p in g if p]); return a.reshape(-1, 2)
def spot(e):
    if e['type'] == 'node': return tuple(float(v) for v in world(e['lon'], e['lat']))
    b = e['bounds']; return tuple(float(v) for v in world((b['minlon'] + b['maxlon']) / 2, (b['minlat'] + b['maxlat']) / 2))
def area(e):
    """Polygon (with holes) of a closed way or a multipolygon relation."""
    if e['type'] == 'way':
        a = line(e)
        if len(a) < 4: return None
        p = Polygon(a).buffer(0); return p if p.area > 1 else None
    outer, inner = [], []
    for m in e.get('members', []):
        if m.get('geometry'): (inner if m.get('role') == 'inner' else outer).append(LineString([world(p['lon'], p['lat']) for p in m['geometry']]))
    if not outer: return None
    o = unary_union(list(polygonize(unary_union(outer)))); i = unary_union(list(polygonize(unary_union(inner)))) if inner else Polygon(); p = o.difference(i).buffer(0); return p if p.area > 1 else None

"""Water of the map that is dry in the aerial photo: basins osm tags as intermittent, and the square bed before the Marriott Library (osm: fountain;
photo and lidar: a bed with two trees). scene.py makes beds of them in every bake; run as a script it corrects the baked ground in place.
/d/rally/geo/.venv python -X utf8 tools/city/dry_water.py"""
import os, sys, json, gzip
from shapely.geometry import Point
BED = [(2096, 134)]                                                       # a point inside each

def dry(t, g): return t.get('intermittent') == 'yes' or any(g.contains(Point(p)) for p in BED)

if __name__ == '__main__':
    import numpy as np, shapely
    os.chdir('D:/rally/Getaway'); sys.path.insert(0, 'tools/city'); import geo, groundbin
    from shapely.ops import unary_union
    A = [g for e in geo.elements('land') + geo.elements('street') + geo.elements('places') if e['type'] != 'node' and (e['tags'].get('natural') == 'water' or e['tags'].get('amenity') == 'fountain') and (g := geo.area(e)) is not None and dry(e['tags'], g)]
    A = unary_union(A).buffer(.06); print('dry', round(A.area), 'm2'); F = 'public/city/ground.bin'; raw = open(F, 'rb').read(); z = raw[:2] == b'\x1f\x8b'; b = bytearray(gzip.decompress(raw) if z else raw)
    G = groundbin.read('public/city'); g = G['g']; at = g['n'] * 14 + g['tri'] * 12 + g['roads'][0] * g['roads'][1] * 16; m = np.frombuffer(b, np.uint8, g['n'] * 4, at).reshape(-1, 4); wet = np.nonzero(m[:, 1] == 5)[0]
    print('kinds of the wet corners', np.unique(m[wet, 0], return_counts=True)); hit = wet[shapely.contains_xy(A, G['x'][wet], G['z'][wet])]; m[hit, 1] = 4; print('corners', len(hit), 'of', len(wet), 'wet ones')
    open(F, 'wb').write(gzip.compress(bytes(b), 9, mtime=0) if z else bytes(b))

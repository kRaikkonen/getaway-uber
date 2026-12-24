"""Ways down under the streets: tools/city/below/*.json (one a place, each with its sources) -> public/city/below.json, which src/city/below.ts reads.
Checks: floors join, the hole lies inside the floor's outline, nothing is steeper than a car can climb.   python -X utf8 tools/city/below.py"""
import glob, json, math, os
from shapely.geometry import Polygon
from shapely.ops import unary_union
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); ways = []
for f in sorted(glob.glob(os.path.join(ROOT, 'tools/city/below/*.json'))):
    w = json.load(open(f, encoding='utf8'))
    if 'open' not in w: continue
    floor = unary_union([Polygon(s['poly']).buffer(0.01) for s in w['floor']]); hole = Polygon(w['open'])
    out = hole.difference(floor.buffer(0.1)).area
    if out > 0.5: print(w['name'], f'{out:.1f} m2 of the hole have no floor')
    if floor.geom_type != 'Polygon': print(w['name'], 'the floor is in', len(floor.geoms), 'pieces')
    for s in w['floor']:
        for a, b in zip(s['line'], s['line'][1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L and abs(b[2] - a[2]) / L > 0.2: print(w['name'], f'steep: {abs(b[2] - a[2]) / L:.0%} at', a)
    r = lambda P: [[round(v, 2) for v in p] for p in P]
    ways.append({'name': w['name'], 'open': r(w['open']), 'floor': [{'poly': r(s['poly']), 'line': r(s['line'])} for s in w['floor']], 'walls': [r(l) for l in w.get('walls', [])], 'roof': [{'poly': r(s['poly']), 'y': round(s['y'], 2)} for s in w.get('roof', [])]})
json.dump({'ways': ways}, open(os.path.join(ROOT, 'public/city/below.json'), 'w'), separators=(',', ':')); print(len(ways), 'ways:', ', '.join(w['name'] for w in ways))

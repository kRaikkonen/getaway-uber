"""Street dressing: the observers' rows -> public/city/dressing.json (for src/city/dressing.ts) and the rings of the heavy things for the bake.
/d/rally/geo/.venv python tools/city/dressing.py      (rerun whenever tools/city/street_facts/dressing_*.json changes)"""
import json, math, os, glob, collections
D = 'tools/city/street_facts/'
MODELLED = ('Trolley Square water tower', 'steel lattice arch', 'old tram car 801', 'pylon sign figure of the Smith')   # built in tools/landmarks/defs/shops2.py
KINDS = set('bed planter jersey water_barrier barricade panel cones drums fence scaffold crane works_sign cabinet statue bollards bench bike_rack flag banner awning_tables string_lights hydrant newspaper_box kiosk fountain sculpture'.split())
RUNS = {'jersey', 'water_barrier', 'fence', 'scaffold', 'string_lights', 'bed'}
KEEP = ('kind', 'p', 'h', 'size', 'col', 'edge', 'edge_h', 'plants', 'flower', 'mesh', 'chain', 'flag', 'form')
TEMPLE = [[[-1831, -711.9], [-1817.5, -711.9], [-1817.5, -672.7], [-1831, -672.7]], [[-1864, -672.7], [-1877.1, -672.7], [-1877.1, -711.9], [-1864, -711.9]]]   # round the tower groups at both ends (landmark model's walls + 1.5 m)

def form(r):
    """What a thing looks like beyond its kind, from the observer's own words."""
    n, k, h = (r.get('note') or '').lower(), r['kind'], (r.get('size') or [0, 0, 0] + [0])[2] if len(r.get('size') or []) > 2 else 0
    if k == 'kiosk': return next((f for w, f in (('clock', 'clock'), ('toilet', 'toilet'), ('booth', 'booth'), ('pergola', 'pergola'), ('eight-sided', 'octagon'), ('pylon', 'pylon'), ('panel', 'panel')) if w in n), None)
    if k == 'fence': return 'pickets' if 'picket' in n else 'railing' if 'railing' in n or 'yellow posts' in n or r.get('col') == '#2a2a2a' else 'wall' if 'wall' in n and r.get('mesh', 'none') != 'none' else None
    if k == 'sculpture' and 'pylon' in n: return 'pylon'
    if k == 'sculpture': return next((f for w, f in (('letter u', 'letter_u'), ('dome', 'dome'), ('spray', 'spray'), ('bird', 'bird'), ('wind-wheel', 'windwheel'), ('cut-out', 'cutout'), ('figure', 'figure')) if w in n), None)
    if k == 'bike_rack': return 'bikes' if 'bikes' in n else 'scooters' if 'scooter' in n else None
    if k == 'bench' and 'stone' in n: return 'seat'
    if k == 'newspaper_box': return 'mailbox' if 'mail' in n else 'bins' if 'bins' in n else None
    if k == 'fountain' and 'wall' in n: return 'water_wall'

def outline(way, off=1.35):
    """The wall line of an OSM building, moved out: a closed run, building on the right hand."""
    from shapely.geometry import Polygon
    for f in glob.glob('D:/rally/geodata/slc/**/buildings*.json', recursive=True):
        for e in json.load(open(f, encoding='utf8'))['elements']:
            if f"{e['type']}/{e['id']}" != way or 'geometry' not in e: continue
            P = Polygon([((g['lon'] + 111.87) * 111319.5 * math.cos(math.radians(40.7642)), -(g['lat'] - 40.7642) * 111052) for g in e['geometry']]).buffer(off, join_style='mitre').simplify(.6)
            c = list(P.exterior.coords); a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:])); return [[round(v, 2) for v in q] for q in (c if a > 0 else c[::-1])]

def strip(a, b, half):
    dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz)
    if l < .1: return None
    nx, nz = -dz / l * half, dx / l * half
    return [[a[0] + nx, a[1] + nz], [b[0] + nx, b[1] + nz], [b[0] - nx, b[1] - nz], [a[0] - nx, a[1] - nz]]
def disc(p, r, n=8): return [[p[0] + r * math.cos(k * math.tau / n), p[1] + r * math.sin(k * math.tau / n)] for k in range(n)]

out, rings, said = [], [], []
for name in ('downtown', 'east', 'campus'):
    f = f'{D}dressing_{name}.json'
    if not os.path.exists(f): said.append(f'{f}: not there yet'); continue
    for i, r in enumerate(json.load(open(f, encoding='utf8'))):
        k, p = r.get('kind'), r.get('p')
        if k not in KINDS or not p or not all(isinstance(q, (list, tuple)) and len(q) == 2 for q in p): said.append(f'{name} {i}: {k} left out, bad kind or place'); continue
        if k == 'scaffold' and r.get('osm') == 'relation/15568838':
            for q in TEMPLE: out.append({'kind': k, 'p': q, 'size': [0, 0, r['size'][2]], 'col': r['col'], 'mesh': 'none'})
            continue
        if k == 'scaffold' and len(p) < 2 and (q := outline(r.get('osm', ''))): p = q
        if k in RUNS and len(p) < 2 and k not in ('bed',): said.append(f'{name} {i}: {k} has one point only'); continue
        if k == 'sculpture' and any(w in r.get('note', '') for w in MODELLED): said.append(f'{name} {i}: has a model of its own'); continue
        if r.get('sure', 1) < .35: said.append(f'{name} {i}: {k} left out, sure {r["sure"]}'); continue
        q = {a: r[a] for a in KEEP if r.get(a) is not None}
        q |= {'form': f, 'note': r.get('note', '')} if (f := form(r)) else {}; q['size'] = [0, 0, 9] if k == 'statue' and 'Brigham' in r.get('note', '') else q.get('size', [])
        if not q['size']: del q['size']
        q['p'] = [[round(v, 2) for v in a] for a in p]; out.append(q); s = r.get('size') or []
        if k in ('jersey', 'fence', 'scaffold'): rings += [x for a, b in zip(p, p[1:]) if k == 'jersey' and (x := strip(a, b, .31))]
        elif k == 'bed' and len(p) > 2 and r.get('edge', 'stone') != 'none' and r.get('edge_h', .4) > .25: rings.append(p)
        elif k in ('statue', 'sculpture'): rings.append(disc(p[0], (9 if k == 'statue' else min(2.5, max(s[:2] or [1]))) * .3))
        elif k == 'crane': rings.append(disc(p[0], 3.2))
        elif k == 'fountain': rings.append(disc(p[0], 3))
if os.path.exists(D + 'greens_campus.json'): out += json.load(open(D + 'greens_campus.json', encoding='utf8'))     # tools/city/campus_green.py
if os.path.exists(D + 'things_campus.json'): out += json.load(open(D + 'things_campus.json', encoding='utf8'))     # tools/city/campus_things.py
from shapely.geometry import LineString, Point; from shapely import STRtree      # no plants on the steps, at the stands and tables
free = [LineString(r['p']).buffer(r['size'][0] / 2 + .25, cap_style='flat') for r in out if r['kind'] == 'steps'] + [Point(p).buffer(1.1) for r in out if r['kind'] in ('cycle_stands', 'tables') for p in r['p']]
if free:
    T = STRtree(free)
    for r in out:
        if r['kind'] == 'greens': v = r['s']; ok = [i for i in range(0, len(v), 4) if not len(T.query(Point(v[i] / 10, v[i + 1] / 10), 'intersects'))]; said.append(f"plants out of the way of steps, stands and tables: {len(v) // 4 - len(ok)}"); r['s'] = [n for i in ok for n in v[i:i + 4]]
json.dump(out, open('public/city/dressing.json', 'w', encoding='utf8'), separators=(',', ':'))
os.makedirs('tools/city/.cache', exist_ok=True); json.dump([[[round(v, 2) for v in a] for a in r] for r in rings], open('tools/city/.cache/dressing_solids.json', 'w'))
print(len(out), 'things', dict(collections.Counter(r['kind'] for r in out)), len(rings), 'solids'); print(*said, sep='\n')

# Fences, walls, retaining walls, hedges, handrails and gates from osm: where they run is surveyed; what they look like comes from their tags, else the
# plainest of the kind (marked in the provenance). Their height: osm, else the lidar where it saw them clearly, else the usual one.
# Openings: where a street, a drive, a lane or a walk goes through, and at the game's own places.
import json, glob, collections
import numpy as np
import shapely
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union, linemerge
import geo, shape, exact_data
from layout import B, F, geoms
KIND = dict(chain_link=0, wire=0, railing=1, bars=1, metal=1, metal_bars=1, wood=2, slatted=2, wood_boards=2, split_rail=2, picket=2)
USUAL = {0: 1.8, 1: 1.1, 2: 1.8, 3: 1.0, 4: 0., 5: 1.4, 6: .95}                     # chain-link, railing, boards, wall, retaining wall (its height is the step in the ground), hedge, handrail
NOTE = ['']

def run(st, say):
    """[[kind, height, x, z, x, z, ...]]; and st['fence_rings']: what stops a car."""
    h = np.asarray(shape.heights()[1]); lanes = ([LineString(e['p']).buffer(3.) for e in st['edges'] if e['m']['t'] == 'alley'] + [l.buffer(w / 2 + .6) for l, w, t in st['service']])
    M = []
    for x in np.arange(F['x0'], F['x1'] + 1, 200):                                     # the streets in handy pieces
        c = st['roadway'].intersection(box(x, F['z0'], x + 200, F['z1'])); M += [q.buffer(.5) for q in geoms(c)]
    rails = [LineString(r).buffer(2.) for r in st['osm']['rails']]; walks = []
    for e in geo.elements('street'):
        if e['type'] == 'way' and e['tags'].get('highway') in ('footway', 'path', 'cycleway', 'steps', 'pedestrian') and len(c := geo.line(e)) > 1: walks.append(LineString(c))
    places = ([l['poly'].buffer(1.5) for l in st['lots']] + [Point(p['x'], p['z']).buffer(p['r'] * .6) for p in st['pois'] if p['kind'] != 'stop'] + [p.buffer(1.) for p in st['plats']]); other = []
    for f in glob.glob('D:/rally/Getaway/tools/city/street_facts/dressing_*.json'): other += [LineString(r['p']).buffer(1.6) for r in json.load(open(f, encoding='utf8')) if r.get('kind') in ('fence', 'jersey', 'water_barrier') and len(r.get('p') or []) > 1]
    WT = shapely.STRtree(walks); shut = M + lanes + rails + places + other + list(st['live']); ST = shapely.STRtree(shut); view = box(B['x0'] + 2, B['z0'] + 2, B['x1'] - 2, B['z1'] - 2); out = []; rings = []; stat = collections.Counter(); seen = set()
    for e in geo.elements('slc') + geo.elements('street'):
        t = e.get('tags', {}); b = t.get('barrier')
        if e['type'] != 'way' or b not in ('fence', 'wall', 'retaining_wall', 'hedge', 'handrail', 'gate') or e['id'] in seen or len(c := geo.line(e)) < 2: continue
        seen.add(e['id']); l = LineString(c).intersection(view)
        if l.is_empty or l.length < .8: continue
        ft = t.get('fence_type'); k = {'wall': 3, 'retaining_wall': 4, 'hedge': 5, 'handrail': 6, 'gate': 1}.get(b); src = 'osm type'
        if k is None: k = KIND.get(ft); src = 'osm type' if k is not None else 'plainest'; k = 0 if k is None else k
        try: H = float(str(t.get('height', '')).replace('m', '').strip()); src2 = 'osm height'
        except ValueError:
            q = np.array([l.interpolate(s).coords[0] for s in np.arange(.25, l.length, .5)]); i, j = [np.clip(((v - o) * 2).astype(int), 1, m - 2) for v, o, m in ((q[:, 1], F['z0'], h.shape[0]), (q[:, 0], F['x0'], h.shape[1]))]; top = np.max([h[i + a, j + d] for a in (-1, 0, 1) for d in (-1, 0, 1)], 0); lo, hi = np.percentile(top, [30, 60])
            H, src2 = (float(lo), 'lidar height') if k not in (4, 6) and .6 < lo < 2.8 and hi - lo < .7 else (USUAL[k], 'step in the ground' if k == 4 else 'usual height')
        H = float(np.clip(H, .4, 3.2)) if k != 4 else 0.
        cut = [shut[j] for j in ST.query(l, predicate='intersects')]
        if k in (0, 1, 2, 5, 3): cut += [walks[j].buffer(1.1) for j in WT.query(l, predicate='intersects') if walks[j].intersection(l.buffer(1.)).length < 6]     # a walk that crosses; one that runs along stays outside
        g = l.difference(unary_union(cut))
        g = linemerge(g) if g.geom_type == 'MultiLineString' else g
        for q in geoms_line(g):
            if q.length < 1.2: continue
            q = q.simplify(.08); p = np.asarray(q.coords); out.append([k, round(H, 2)] + [round(float(v), 2) for v in p.ravel()]); stat[f'{b}: {src}, {src2}'] += round(q.length)
            w = {3: .16, 4: .2, 5: .4}.get(k, .06)
            for a, d in zip(p[:-1], p[1:]):
                L = float(np.hypot(*(d - a)))
                if L > .3: n = np.array([a[1] - d[1], d[0] - a[0]]) / L * w; rings.append([a + n, d + n, d - n, a - n])
    for k, H, *c in exact_data.NAMED:
        out.append([k, H] + [float(v) for v in c])
        if k in (9, 10, 3): a, d = np.array(c[:2]), np.array(c[2:]); n = np.array([a[1] - d[1], d[0] - a[0]]) / np.hypot(*(d - a)) * (.06 if k == 10 else .2); rings.append([a + n, d + n, d - n, a - n])
    import terrace; more, solid = terrace.things(); out += more; rings += solid
    st['fence_rings'] = rings; NOTE[0] = dict(metres={k: int(v) for k, v in stat.items()}, note='line: osm. "plainest": osm names no kind, drawn as a chain-link fence; heights as said, colours are the usual ones'); say('fences and walls', len(out), 'pieces', dict(stat), 'solids', len(rings)); return out

def geoms_line(g): return [g] if g.geom_type == 'LineString' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'LineString']

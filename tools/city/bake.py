# Bakes the city: python tools/city/bake.py [all|data|mesh|fields|far]   (geo venv; the 'fields' step runs torch in the other venv)
import sys, os, json, math, gzip, pickle, collections, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, exact, warnings
warnings.filterwarnings('ignore', message='Invalid shape')
from scipy import ndimage as ndi
import shapely
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import roads as R, layout as Y
from roads import B
from layout import F, W1, H1, W2, H2, WALK, KERB, geoms

from area import OUT, CACHE as TMP, PUB
os.makedirs(OUT + 'tex', exist_ok=True); os.makedirs(TMP, exist_ok=True)
t0 = time.time()
def say(*a): print(f'[{time.time() - t0:5.1f}]', *a, flush=True)

def sdf_field(roadway):
    """Signed distance to the kerb line (positive on the roadway), 1 m grid, dm in int8."""
    inside = Y.raster([roadway], 1, 6)[3::6, 3::6]   # fine, then the cell middles: PIL outlines would be up to a cell off
    d = np.full((H1, W1), 12.7, np.float32)
    for g in geoms(roadway):
        for r in [g.exterior, *g.interiors]:
            p = np.asarray(r.coords)
            for (ax, az), (bx, bz) in zip(p[:-1], p[1:]):
                L = math.hypot(bx - ax, bz - az); n = max(1, int(L / 24))
                for k in range(n):
                    x0, z0, x1, z1 = ax + (bx - ax) * k / n, az + (bz - az) * k / n, ax + (bx - ax) * (k + 1) / n, az + (bz - az) * (k + 1) / n
                    i0, i1 = max(0, int(min(x0, x1) - F['x0'] - 13)), min(W1, int(max(x0, x1) - F['x0'] + 14)); j0, j1 = max(0, int(min(z0, z1) - F['z0'] - 13)), min(H1, int(max(z0, z1) - F['z0'] + 14))
                    if i1 <= i0 or j1 <= j0: continue
                    X = F['x0'] + np.arange(i0, i1) + .5; Z = (F['z0'] + np.arange(j0, j1) + .5)[:, None]
                    dx, dz = x1 - x0, z1 - z0; t = np.clip(((X - x0) * dx + (Z - z0) * dz) / (dx * dx + dz * dz + 1e-9), 0, 1)
                    np.minimum(d[j0:j1, i0:i1], np.hypot(X - x0 - t * dx, Z - z0 - t * dz), out=d[j0:j1, i0:i1])
    # the sign from the polygon raster; right at the line the raster may be half a cell off, which the smoothing hides
    return np.where(inside, d, -d)

def canopies(B):
    """The roofs over the pumps of the real filling stations."""
    out = []
    for b in B:
        t = b['t']; g = b['g']; c = g.centroid
        if t.get('amenity') != 'fuel' or t.get('building') != 'roof' or not (R.B['x0'] + 15 < c.x < R.B['x1'] - 15 and R.B['z0'] + 15 < c.y < R.B['z1'] - 15): continue
        out.append(dict(b=b, c=(c.x, c.y), g=max(geoms(g), key=lambda q: q.area), name=t.get('name', '')))
    return out

def over_the_edge(B, say):
    """Houses that reach over the edge of the surveyed field: what lies outside takes the height its nearest surveyed part has, not a guess drawn out from it."""
    import geo
    S = geo.lidar('dsm'); fb = box(F['x0'] + 1, F['z0'] + 1, F['x1'] - 1, F['z1'] - 1); n = 0
    def tops(g):
        g = g.intersection(fb)
        if g.area < 4: return None
        x0, z0, x1, z1 = g.bounds; i, j = int((x0 - F['x0']) * 2), int((z0 - F['z0']) * 2); a = np.asarray(S[j:int((z1 - F['z0']) * 2) + 1, i:int((x1 - F['x0']) * 2) + 1]) - 1290.
        m = shapely.contains_xy(g, *np.meshgrid(F['x0'] + (np.arange(a.shape[1]) + i + .5) / 2, F['z0'] + (np.arange(a.shape[0]) + j + .5) / 2)); return a[m] if m.sum() > 6 else None
    for b in B:
        if fb.contains(b['g']): continue
        T_ = [tops(v['g']) for v in b['vols']]; known = [(v['g'], float(np.median(t))) for v, t in zip(b['vols'], T_) if t is not None]; al = tops(b['g']); al = float(np.median(al)) if al is not None else None; n += 1
        for v, t in zip(b['vols'], T_):
            if t is not None and v['g'].intersection(fb).area > .6 * v['g'].area and v['p'][1] == v['p'][2] == 0 and v['p'][0] < np.percentile(t, 98) + 1.5: continue
            z = float(np.median(t)) if t is not None else min(known, key=lambda k: k[0].distance(v['g']))[1] if known else al
            if z is not None: v['p'] = np.array([z, 0., 0.]); v['par'] = 0.
    say('houses over the edge of the field set level', n)

def tame(B, say):
    """A sloped roof piece fitted to few cells can shoot far over (or under) what the lidar saw at its corners: such a slope is made gentler until it no longer does."""
    import geo
    S = geo.lidar('dsm'); n = 0
    for b in B:
        for v in b['vols']:
            p = v['p']
            if p[1] == p[2] == 0: continue
            c = np.vstack([np.asarray(q.exterior.coords) for q in geoms(v['g'])] or [np.zeros((0, 2))]); x0, z0, x1, z1 = v['g'].bounds; i, j = max(0, int((x0 - F['x0']) * 2)), max(0, int((z0 - F['z0']) * 2)); a = np.asarray(S[j:int((z1 - F['z0']) * 2) + 1, i:int((x1 - F['x0']) * 2) + 1]) - 1290.
            if not a.size or not len(c): continue
            a = a[shapely.contains_xy(v['g'], *np.meshgrid(F['x0'] + (np.arange(a.shape[1]) + i + .5) / 2, F['z0'] + (np.arange(a.shape[0]) + j + .5) / 2))]
            if len(a) < 6: continue
            hi, lo = np.percentile(a, 97) + .7, np.percentile(a, 3) - .7; m = float(np.median(a)); t = p[0] + p[1] * c[:, 0] + p[2] * c[:, 1]
            if t.max() <= hi + .3 and t.min() >= lo - .3: continue
            q = v['g'].centroid; d = p[1] * (c[:, 0] - q.x) + p[2] * (c[:, 1] - q.y); k = min(1., (hi - m) / max(d.max(), 1e-6), (m - lo) / max(-d.min(), 1e-6)); v['p'] = np.array([m - k * (p[1] * q.x + p[2] * q.y), k * p[1], k * p[2]]); n += 1
    say('roof slopes made gentler', n)

def first():
    import shape, geo, facts, aerial, scene, houses
    B0 = pickle.load(open(geo.C + 'shapes.pkl', 'rb'))['B']; D, cov = aerial.run(say); bl = [p for b in B0 for p in geoms(b['g'])]
    fbox = box(F['x0'] + 1, F['z0'] + 1, F['x1'] - 1, F['z1'] - 1); B0 = [b for b in B0 if b['g'].intersects(fbox)]
    over_the_edge(B0, say); tame(B0, say)
    PS = [LineString(geo.line(e)).buffer(2.3, cap_style='flat', join_style='mitre') for e in geo.elements('street') if e['type'] == 'way' and e['tags'].get('highway') == 'service' and (e['tags'].get('tunnel') == 'building_passage' or e['tags'].get('covered') == 'yes') and e['tags'].get('layer', '0') in ('0', '1')]; passages = unary_union(PS)
    osm, pos, edges, stubs, isles, src = R.make(bl, passages, say, [p for b in B0 if facts.kind(b, b['g'].area, 5., 0.)[0] != 'roof' for p in geoms(b['g'])]); say('graph', len(edges), 'edges', sum(e['trax'] for e in edges), 'with tracks', len(isles), 'medians')
    Y.trim_ends(edges, pos, say)
    import trax; PL = osm['platforms']; plat = unary_union(PL).buffer(1.5)
    way = unary_union([LineString(e['p']).buffer(e['w'] / 2, cap_style='flat') for e in edges + stubs if e['m']['t'] != 'alley']); n = len(B0)   # what the lidar saw standing in a street (cranes, lorries, scaffolds) is no building
    B0 = [b for b in B0 if b['t'].get('amenity') == 'shelter' or b['g'].intersects(plat) or b['g'].intersection(way).area < (.4 if b['id'][0] == 'lidar' else .9) * b['g'].area]; say('things in the road that are no buildings', n - len(B0))
    rows, prov = facts.table(B0, D, np.load(geo.C + 'shadow.npy', mmap_mode='r'), say); houses.finish_rows(rows, B0)
    roadway = trax.with_road(Y.streets(edges, stubs, isles, osm['wide']), trax.beds(osm['tracks'], PL), PL, isles); say('roadway', round(roadway.area)); BT = STRtree([b['g'] for b in B0])
    for e in edges:
        if e['m'].get('passage'): e['m']['roofs'] = [B0[j]['g'] for j in BT.query(LineString(e['p'])) if B0[j]['g'].intersects(LineString(e['p']))]
    alu = unary_union([LineString(e['p']).buffer(1.8) for e in edges if e['m']['t'] == 'alley']); cut = roadway.buffer(.3).union(alu).union(passages); live = []; clipped = 0.
    for b in B0:
        q = Polygon() if b['type'] == 'roof' else unary_union([v['g'] for v in b['vols'] if not v['up']]); w = q.difference(cut); clipped += q.area - w.area
        for p in geoms(w.buffer(.05, join_style='mitre').buffer(-.05, join_style='mitre').simplify(.05)):
            if p.area > 3: live.append(Polygon(p.exterior) if not p.interiors or max(Polygon(i).area for i in p.interiors) < 60 else p)
    ring = []
    for p in live:                                               # walls know no holes: a courtyard big enough to stand in opens by a slit
        if p.interiors: c = p.centroid; p = p.difference(unary_union([LineString([Polygon(i).centroid, (Polygon(i).centroid.x + 400, Polygon(i).centroid.y)]).buffer(.02) for i in p.interiors if Polygon(i).area >= 60])); ring += [Polygon(q.exterior) for q in geoms(p) if q.area > 3]
        else: ring.append(p)
    live = ring; say('solid outlines', len(live), 'cut away for streets and passages m2', round(clipped))
    st = dict(plats=PL, osm=osm, pos=pos, edges=edges, stubs=stubs, isles=isles, roadway=roadway, live=live, B=B0, rows=rows, prov=prov, passages=passages, pillars=[], base=1291., wsrc=src)
    U = scene.vectors(st, say); st['U'] = U; cans = []
    for c in canopies(B0):
        r = np.asarray(c['g'].minimum_rotated_rectangle.exterior.coords)[:4]; e = min((e for e in edges if e['m']['t'] != 'alley'), key=lambda e: LineString(e['p']).distance(Point(c['c']))); l = LineString(e['p']); f = l.interpolate(l.project(Point(c['c']))); d = np.array([c['c'][0] - f.x, c['c'][1] - f.y]); d /= np.hypot(*d); u = r[1] - r[0]; u /= np.hypot(*u); v = np.array([-u[1], u[0]]); n = max((u, -u, v, -v), key=lambda q: q @ d); t = np.array([-n[1], n[0]]); pr = lambda q: (r - np.array(c['c'])) @ q
        w, dd = np.ptp(pr(t)), np.ptp(pr(n)); cans.append(dict(c, w=float(w), d=float(dd), t=t, n=n, f=np.array(c['c']) - n * dd / 2, h=Y.head(-n)))
    st['cans'] = cans; return st

def modelled():
    """What the landmarks' workshop has built by hand: the OSM ways and the plots to leave out here (docs/landmarks.json, landmarks/skip.json; only where the model is there), and the outlines that have to stay solid."""
    # TMP/marks: copies of index.json, skip.json, outlines.json and docs/landmarks.json taken together before the bake, so that what a modeller adds meanwhile stays out
    D = TMP + 'marks/' if os.path.exists(TMP + 'marks/index.json') else PUB + 'landmarks/'; ids = set(json.load(open(D + 'index.json'))); have = lambda q: q['id'] in ids; ways = {o for q in json.load(open(D + 'landmarks.json' if 'marks/' == D[-6:] and D != PUB + 'landmarks/' else R.ROOT + '/docs/landmarks.json', encoding='utf8')) if have(q) for o in q['osm']}; plots, solid = [], []
    if os.path.exists(D + 'skip.json'):
        for q in json.load(open(D + 'skip.json', encoding='utf8')):
            if have(q): ways |= set(q['osm']); plots += [Polygon(r).buffer(0) for r in q['areas'] if len(r) > 2]
    if os.path.exists(D + 'outlines.json'): solid = [Polygon(np.reshape(r, (-1, 2))).buffer(0) for r in json.load(open(D + 'outlines.json')) if len(r) > 5]
    import geo; high = [geo.area(e) for e in geo.elements('slc') if e['type'] == 'way' and 'way/%s' % e['id'] in ways and e['tags'].get('building') == 'bridge' and e['tags'].get('layer', '0') > '0']      # one drives and walks under a bridge between houses
    if high: high = unary_union(high); n = len(solid); solid = [p for p in solid if p.intersection(high).area < .6 * p.area]; say('outlines of high bridges: not solid', n - len(solid))
    from exact_data import WALKWAY
    if WALKWAY[0] in ids: solid.append(box(*WALKWAY[1]))
    return ways, plots, solid

def step_data(again=False):
    import shape, geo, facts, aerial, scene, houses, names, furnish
    MD = modelled()                                            # as it stands at the very start: the workshop goes on meanwhile
    if not os.path.exists(geo.C + 'shapes.pkl'): shape.run(say)
    p = TMP + 'streets.pkl'                                    # the slow, settled half: kept for 'again'
    if again and os.path.exists(p): st = pickle.load(open(p, 'rb')); say('kept', len(st['edges']), 'edges')
    else: st = first(); pickle.dump(st, open(p, 'wb'))
    import exact; exact.changed(st, say); tame(st['B'], say); st['rows'], st['prov'] = facts.table(st['B'], np.load(geo.C + 'delit.npy', mmap_mode='r'), np.load(geo.C + 'shadow.npy', mmap_mode='r'), say); houses.finish_rows(st['rows'], st['B'])   # new street facts count at once
    import streets
    for e in st['edges'] + st['stubs']: e['marks'] = streets.marks(e)
    exact.apply(st, say); streets.tapers(st['edges'] + st['stubs'], say)
    for e in st['edges'] + st['stubs']:                        # split carriageways lost their street's name on the way
        if not e['m']['n'] and e['lay']: e['m']['n'] = next((t['name'] for t in e['lay']['tags'] if t.get('name')), '')
    cut = st['roadway'].buffer(.3).union(unary_union([b['g'].buffer(1.) for b in st['B'] if b['type'] == 'roof'])).union(st['passages'])   # under a canopy one drives, whoever models it
    cut = cut.union(unary_union([LineString(e['p']).buffer(1.8) for e in st['edges'] if e['m']['t'] == 'alley'])); more = [q for g in MD[2] for q in geoms(g.difference(cut).buffer(-.4, join_style='mitre').buffer(.4, join_style='mitre').simplify(.05)) if q.area > 3]
    st['live'] = st['live'] + [Polygon(q.exterior) for q in more]; say('solid outlines of the models', len(more))
    B0, edges, stubs, live, roadway, cans, U = (st[k] for k in ('B', 'edges', 'stubs', 'live', 'roadway', 'cans', 'U'))
    PT = STRtree(MD[1]) if MD[1] else None; built = [b['g'] for b in B0 if '%s/%s' % b['id'] in MD[0] or PT is not None and len(PT.query(b['g'].representative_point(), predicate='within'))]
    pois, lots, spawns = Y.places(edges, live, None, roadway, [p for p in st['parking_osm']], cans, say, built, [q for g in MD[2] for q in geoms(g)]); st.update(pois=pois, lots=lots, spawns=spawns)
    say('places', collections.Counter(p['kind'] for p in pois), 'spawns', len(spawns), 'lot shifts', [round(l['dist']) for l in lots])
    g = Y.hollow(Y.ground(edges, st['pos'], st['plats'])) - st['base']; say('ground', g.min(), g.max()); st['g'] = g; sdf = sdf_field(roadway); st['sdf'] = sdf; say('sdf'); import terrace; terrace.levels(g, st['base'], sdf, say)
    scene.maps(st, OUT, say); st['surf'] = scene.surface(st, U, sdf)
    st['skip'] = set(MD[0]); PT = STRtree(MD[1]) if MD[1] else None; st['skip'] |= {'%s/%s' % b['id'] for b in B0 if PT is not None and len(PT.query(b['g'].representative_point(), predicate='within')) and len(PT.query(b['g'].centroid, predicate='within'))}
    MU = STRtree(MD[2]); inside = {'%s/%s' % b['id'] for b in B0 if b['type'] != 'roof' and '%s/%s' % b['id'] not in st['skip'] and sum(MD[2][k].intersection(b['g']).area for k in MU.query(b['g'])) > (.85 if b['id'][0] == 'lidar' else .9) * b['g'].area}; st['skip'] |= inside; say('pieces that stand inside a model', sorted(inside))
    say('left out for models: ways', len(MD[0]), 'with those on their plots', len(st['skip']))
    st['namelist'] = facts.names(B0, say); words = ['st:' + n for n in sorted({e['m']['n'] for e in edges + stubs if e['m']['n']})] + list(dict.fromkeys(n[0] for n in st['namelist'])); st['rects'], st['atlas'] = names.atlas([w[3:] if w.startswith('st:') else w for w in words], OUT + 'tex/names.png'); st['names_index'] = {w: i for i, w in enumerate(words)}; say('atlas', st['atlas'], len(words))
    M_, D_ = houses.build(st, say); houses.boards(st, D_, say); st['meshes'] = (M_, D_)
    st['drives'] = [LineString(e['p']).buffer(3.) for e in edges if e['m']['t'] == 'alley'] + [l.buffer(w / 2) for l, w, t in st['service']]
    import relief; relief.build(st, say)
    furnish.run(st, say); say('furniture', {k: len(v) for k, v in st['furn'].items()}); st['posts'] += [list(p) for p in st['pillars']]
    import iron; iron.run(st, say)
    for b in B0:
        for v in b['vols']: v.pop('h', None)
    pickle.dump(st, open(TMP + 'state.pkl', 'wb')); write_data(st); write_facts(st); return st

def write_facts(st):
    """provenance.json and credits.json"""
    P = st['prov']; per = {}
    for r, p in zip(st['rows'], P):
        q = per.setdefault(p['id'], dict(name=p['name'], type=p['type'], height=p['height'], levels=p['levels'], roof=p['roof'], colour=p['colour'], facade=p['facade']))
        for k in ('levels', 'colour', 'facade'):
            if 'default' in q[k] and 'default' not in p[k]: q[k] = p[k]
    n = len(per); share = {k: {v: round(c / n, 4) for v, c in collections.Counter(q[k] for q in per.values()).most_common()} for k in ('height', 'levels', 'roof', 'colour', 'facade')}; area = {b['g'].area for b in st['B']}
    A = {'%s/%s' % b['id']: b['g'].area for b in st['B']}; tot = sum(A.get(i, 0) for i in per); by_area = {k: {v: round(sum(A.get(i, 0) for i, q in per.items() if q[k] == v) / tot, 4) for v in share[k]} for k in share}
    w = st['wsrc']; tidy = lambda c: {k: round(v / sum(c.values()), 3) for k, v in c.items()}
    streets = dict(widths=tidy(w['width']), lanes=tidy(w['lanes']), crossings=st.get('fprov_cross', {}), bays=st.get('fprov_bays', {}), read_line_by_line=exact.NOTE, furniture=dict(st['fprov']), roadway=st.get('fprov_iron', {}), signs_on_the_road=dict(st.get('fprov_arrows', {})) | dict(st.get('fprov_signs', {})) | dict(note='kinds: osm turn:lanes and cycleway; shapes and distances: the American manual'), medians=len(st['isles']), ground=dict(st.get('relief', {}).get('note', {})))
    json.dump(dict(note='Where each building\'s height, storeys, roof colour, wall colour and facade come from. "type default" = the plainest face of its type: nothing is known.', game_places='garages, paint shops, impound yards, car-park hideouts, the wash tunnel and the breakers have no counterpart in the city; they stand on free ground only. Filling stations and underpasses are real ones.', shares=share, shares_by_floor_area=by_area, streets=streets, buildings=per), open(OUT + 'provenance.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
    json.dump([dict(what='Lidar heights and ground (Salt Lake County, 2023)', who='Utah Geospatial Resource Center (UGRC)', licence='CC BY 4.0', text='Lidar elevation data: Utah Geospatial Resource Center, CC BY 4.0'), dict(what='Buildings, streets, trees, names, street furniture', who='OpenStreetMap contributors', licence='ODbL 1.0', text='© OpenStreetMap contributors, ODbL'), dict(what='Ground and roof colours', who='USDA/USGS NAIP', licence='public domain', text='Aerial imagery: USGS / NAIP, public domain')] + json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../vehicle/credits.json'), encoding='utf-8')), open(OUT + 'credits.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    say('shares by building', json.dumps(share)); say('shares by floor area', json.dumps(by_area)); say('streets', json.dumps(streets, ensure_ascii=False))

def write_data(st):
    g, sdf, surf = st['g'], st['sdf'], st['surf']; edges, pos = st['edges'], st['pos']
    ids = {}; nodes = []
    for e in edges:
        for k in (e['a'], e['b']):
            if k not in ids: ids[k] = len(nodes); x, z = pos[k]; nodes.append([round(float(x), 2), round(float(Y.bil(g, x, z)), 2), round(float(z), 2)])
    E = [dict(a=ids[e['a']], b=ids[e['b']], w=e['w'], l=(e['lay']['f'] + e['lay']['b']) if e['lay'] else 1, o=1 if e['lay'] and e['lay']['oneway'] else 0, t=e['m']['t'], n=e['m']['n'], s=2 if e['m'].get('sf') == 'gravel' else 1,
              p=[round(float(v), 2) for q in LineString(e['p']).simplify(.08).coords for v in q]) for e in edges]
    pois = [dict(kind=p['kind'], name=p['name'], x=round(float(p['x']), 2), y=round(float(Y.bil(g, p['x'], p['z']) + (0 if p['kind'] == 'stop' else KERB)), 2), z=round(float(p['z']), 2), heading=round(p['heading'], 4), r=p['r'], sub=p['sub']) for p in st['pois']]
    lots = [dict(kind=l['kind'], poi=l['poi'], w=l['w'], d=l['d'], front=[round(float(v), 2) for v in l['front']], t=[round(float(v), 5) for v in l['t']], n=[round(float(v), 5) for v in l['n']]) for l in st['lots']]
    # solids: houses grown together over gaps no car fits through, then the structures and the border
    u = unary_union(st['live']).buffer(1., join_style='mitre').buffer(-1., join_style='mitre').simplify(.06)
    rings = [np.asarray(q.exterior.coords)[:-1] for q in geoms(u)] + [np.asarray(q.exterior.coords)[:-1] for q in st['solid']]; high = len(rings); p = R.ROOT + '/tools/city/.cache/dressing_solids.json'
    if os.path.exists(p):                                        # recorded barriers, stone beds, statue feet: they stop a car, not a look. None on a street's middle line, that has to stay open
        L_ = STRtree([LineString(e['p']) for e in edges]); D_ = [Polygon(r).buffer(0) for r in json.load(open(p)) if len(r) > 2]; free = unary_union([Point(p['x'], p['z']).buffer(2.) for p in st['pois']]); keep = [q for d in D_ for q in geoms(d) if q.area > .05 and not box(*exact.OLD_POSTS).contains(q) and not q.intersects(free) and not len(L_.query(q.buffer(1.2), predicate='intersects'))]; rings += [np.asarray(q.exterior.coords)[:-1] for q in keep]; say('solid street dressing', len(keep), 'of', len(D_))
    rings += [np.asarray(q) for q in st.get('fence_rings', [])]                 # fences and walls: they stop a car, a look goes over or through
    area = lambda p: .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    rings = [p if area(p) > 0 else p[::-1] for p in rings]
    off = np.cumsum([0] + [len(p) for p in rings]).astype(np.uint32); verts = np.vstack(rings).astype(np.float32)
    nb = len(geoms(u)); ce = STRtree([LineString(e['p']) for e in edges]); pf = unary_union(st['plats']).buffer(.5)      # what stands on a platform in the very line of a street is no obstacle: that line has to stay open
    posts = [p for p in st['posts'] if not (pf.contains(Point(p[0], p[1])) and len(ce.query(Point(p[0], p[1]).buffer(2.3), predicate='intersects')))]; say('posts on platforms left open', len(st['posts']) - len(posts)); circ = np.array(posts, np.float32).reshape(-1, 3)
    HS = min(360, int(65000 / g.max())); sec = {}; blob = b''
    wear = np.array([[x, z, math.cos(h), math.sin(h), r_, r_, -mm] for k, x, z, h, mm in st['iron']['lids'] for r_ in ((.42 if k == 0 else .16),)] + st['iron']['patches'], float); wear = np.round((wear - [F['x0'], F['z0'], 0, 0, 0, 0, 0]) * [10, 10, 32000, 32000, 100, 100, 1]).astype('<i2')      # lids and patches under the wheels, 0.1 m, 1 cm, 1 mm
    for name, a in dict(wear=wear, height=Y.dxz(np.round(g * HS).clip(0, 65535)).astype('<i2'), sdf=Y.dxz(np.round(sdf * 10).clip(-127, 127)).astype(np.int8), surf=surf, ringOff=off, ringXZ=verts, posts=circ).items():
        blob += b'\0' * (-len(blob) % 4); sec[name] = [len(blob), int(a.size)]; blob += a.tobytes()
    open(OUT + 'city.bin', 'wb').write(gzip.compress(blob, 9, mtime=0))
    J = dict(base=st['base'], bounds=dict(x0=B['x0'], z0=B['z0'], x1=B['x1'], z1=B['z1']), fields=dict(x0=F['x0'], z0=F['z0'], w2=W2, h2=H2, w1=W1, h1=H1), kerb=KERB, heightScale=1 / HS, delta=1,
             graph=dict(nodes=nodes, edges=E), pois=pois, lots=lots, spawns=[dict(x=round(float(s['x']), 2), z=round(float(s['z']), 2), heading=round(s['heading'], 4)) for s in st['spawns']],
             houses=nb, low=high, bumps=st['relief']['bumps'], dips=st['relief']['dips'], platform=Y.PLATFORM, hollows=[[round(v, 1) for v in Y.bowl().bounds] + [round(1410.6 - st['base'], 2)]] + [list(h) for h in exact.HOLLOWS], platforms=[[round(float(v), 2) for v in np.asarray(q.exterior.coords).ravel()] for q in st['plats']], bin=sec, lamps='lamps.json')
    json.dump(J, open(OUT + 'city.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
    gc = np.round(g * 100).astype('<u2'); gc.tofile(OUT + 'ground.r16')
    json.dump(st['lamps'], open(OUT + 'lamps.json', 'w'), separators=(',', ':'))
    say('written', len(blob), 'raw', os.path.getsize(OUT + 'city.bin'), 'gz; json', os.path.getsize(OUT + 'city.json'), 'nodes', len(nodes), 'edges', len(E), 'rings', len(rings), 'posts', len(circ), 'lamps', len(st['lamps']))

def halves():
    """The phone's pictures: it shows them at half the size anyway, so it need not load more."""
    from PIL import Image; Image.MAX_IMAGE_PIXELS = None
    for f, o in (('yard.jpg', dict(quality=82)), ('far.jpg', dict(quality=84)), ('names.png', dict(optimize=True))):
        i = Image.open(OUT + 'tex/' + f); a, b = f.split('.'); i.resize((i.width // 2, i.height // 2), Image.LANCZOS).save(OUT + f'tex/{a}_half.{b}', **o)

if __name__ == '__main__':
  for what in sys.argv[1:] or ['all']:
    if what in ('all', 'data', 'again'): st = step_data(what == 'again')
    if what in ('all', 'mesh'):
        import mesh, scene; st = pickle.load(open(TMP + 'state.pkl', 'rb')); mesh.run(st, OUT, say); write_facts(st)
    if what in ('all', 'fields'):
        import fields_in; fields_in.run(pickle.load(open(TMP + 'state.pkl', 'rb')), OUT, TMP, say)
        subprocess.check_call(['D:/code2sg/.venv_ol/Scripts/python.exe', os.path.dirname(os.path.abspath(__file__)) + '/skyvis.py', TMP, OUT])
    if what in ('all', 'far'):
        import far; far.run(pickle.load(open(TMP + 'state.pkl', 'rb')), OUT, say); halves()

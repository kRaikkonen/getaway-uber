# What is known of every building's face: storeys, wall colour and material, windows, shop fronts, names. Order of trust: OSM tags,
# photographs (photo_facts.py), measurement (lidar height, aerial colour), then the plainest default of its type. Everything is recorded.
import numpy as np, math, collections, re
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
import geo, shape, layout as Y
from layout import F, geoms
from photo_facts import BY_NAME
L_ = dict(asphalt=0, asphalt2=1, concrete=2, brick=7, plaster=8, stone=9, board=10, metal=11, wood=14)
CSS = dict(white=(245, 245, 245), silver=(192, 192, 192), grey=(128, 128, 128), gray=(128, 128, 128), black=(25, 25, 25), brown=(110, 70, 45), red=(150, 45, 35), tan=(200, 175, 140), beige=(225, 210, 180), green=(60, 100, 60), blue=(60, 90, 140), yellow=(220, 200, 110), orange=(200, 110, 50), maroon=(90, 25, 25), darkgrey=(70, 70, 70), lightgrey=(200, 200, 200), lightgray=(200, 200, 200), darkgray=(70, 70, 70))
def colour(v, k=.82):
    """A tag's colour as linear albedo."""
    if not v: return None
    v = v.strip().lower(); m = re.fullmatch(r'#?([0-9a-f]{6}|[0-9a-f]{3})', v); c = None
    if m: h = m[1]; h = ''.join(q * 2 for q in h) if len(h) == 3 else h; c = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    elif v.replace(' ', '') in CSS: c = CSS[v.replace(' ', '')]
    if not c: return None
    a = np.array(c) / 255.; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    y = max(float(a @ np.array([.2126, .7152, .0722])), 1e-4); a = np.maximum(a / y, 1e-3) ** .7; a *= y / float(a @ np.array([.2126, .7152, .0722]))     # a colour picked from a picture has been through a camera's contrast, and goes through ours again: half of what that adds to its strength is taken off, the brightness stays
    return np.clip(a * k, .012, .72)
MAT = {'brick': ((.165, .088, .066), 'brick', 2.1), 'glass': ((.10, .105, .11), 'metal', 3.), 'metal': ((.30, .30, .30), 'metal', 3.), 'stone': ((.36, .33, .28), 'plaster', 3.), 'concrete': ((.31, .29, .26), 'concrete', 5.5), 'copper': ((.16, .26, .22), 'metal', 3.), 'sandstone': ((.38, .27, .18), 'plaster', 3.), 'stucco': ((.42, .38, .31), 'plaster', 2.8), 'plaster': ((.42, .38, .31), 'plaster', 2.8), 'wood': ((.42, .40, .36), 'board', .9), 'vinyl': ((.5, .49, .46), 'board', .9)}
# type: storey m, bay m, window share w h, sill share, reveal m, panes, transom, glass mirror, share lit, wall colour, layer, tile, window glass tint, frame 0 dark..1 white, ground floor (0 as above, 1 shop, 2 lobby)
T_ = lambda st, bay, w, h, sill, rev, pan, tr, mir, lit, col, lay, tile, tint, frame, gf: dict(st=st, bay=bay, w=w, h=h, sill=sill, rev=rev, pan=pan, tr=tr, mir=mir, lit=lit, col=col, lay=lay, tile=tile, tint=tint, frame=frame, gf=gf)
TYPES = dict(
    house=T_(2.8, 3.2, .36, .50, .28, .10, 1, 1, .07, .42, (.46, .44, .40), 'board', .55, (.9, .95, .92), .95, 0), garage=T_(2.7, 3.4, 0, 0, 0, .05, 1, 0, .07, .0, (.44, .42, .38), 'board', .55, (.9, .95, .92), .9, 0),
    apartments=T_(3.0, 3.3, .50, .56, .20, .14, 2, 0, .10, .44, (.38, .35, .30), 'plaster', 2.8, (.82, .88, .88), .5, 0), hotel=T_(3.2, 3.6, .50, .52, .26, .16, 1, 0, .14, .42, (.40, .37, .32), 'plaster', 3., (.75, .8, .82), .15, 2),
    office=T_(3.9, 3., .72, .56, .26, .20, 1, 0, .18, .38, (.34, .32, .29), 'concrete', 5.5, (.62, .72, .76), .1, 2), tower=T_(3.95, 1.55, .90, .72, .14, .08, 1, 0, .24, .42, (.22, .22, .22), 'metal', 3., (.55, .72, .8), .08, 2),
    commercial=T_(4.2, 3.6, .50, .48, .28, .18, 1, 0, .10, .30, (.36, .33, .29), 'plaster', 3., (.8, .86, .86), .15, 1), oldbrick=T_(4.0, 2.7, .48, .58, .22, .24, 1, 1, .08, .34, (.165, .088, .066), 'brick', 2.1, (.85, .9, .9), .35, 1),
    retail=T_(4.6, 5., .40, .30, .5, .14, 1, 0, .1, .3, (.38, .35, .31), 'plaster', 3.2, (.8, .86, .86), .15, 1), industrial=T_(5., 6., .30, .16, .66, .12, 3, 0, .09, .2, (.35, .33, .30), 'plaster', 3.2, (.8, .86, .84), .2, 0),
    university=T_(4.0, 3.4, .54, .56, .24, .26, 2, 1, .12, .36, (.26, .20, .155), 'brick', 2.1, (.72, .82, .8), .2, 0), school=T_(3.9, 3.6, .62, .5, .3, .2, 3, 1, .1, .3, (.21, .125, .09), 'brick', 2.1, (.8, .86, .84), .4, 0),
    church=T_(6., 4.2, .30, .62, .2, .35, 1, 1, .07, .2, (.24, .15, .11), 'brick', 2.1, (.6, .55, .5), .2, 0), civic=T_(4.2, 3.2, .46, .58, .22, .35, 1, 1, .1, .32, (.38, .35, .30), 'plaster', 3., (.85, .9, .88), .25, 0),
    parking=T_(3.1, 8.4, .95, .54, .34, .45, 0, 0, 0., 1., (.31, .29, .26), 'concrete', 5., (1, 1, 1), .3, 0), roof=T_(9., 9., 0, 0, 0, .05, 1, 0, 0, 0, (.45, .45, .44), 'metal', 3., (1, 1, 1), .3, 0), plain=T_(3.6, 3.4, .42, .46, .3, .14, 1, 0, .08, .3, (.38, .36, .32), 'plaster', 3., (.85, .9, .9), .4, 0))

# where a second colour goes; words of the observers that name something a wall of numbers has not (doors, porches, tracery) are left out
WHERE = {'ground': 1, 'spandrel': 2, 'floor band': 2, 'top floor': 3, 'corner': 4, 'pier': 5, 'gable': 6, 'dormer': 6, 'vertical bay': 7, 'recessed strip': 7}
LOOK = ('bay', 'w', 'h', 'sill', 'pan', 'tr', 'mir', 'frame', 'gf')
def street(say=print):
    """What people saw from the street (docs/STREET_FACTS.md): {osm id: row}, [zone rows]. Files that are missing or half written are skipped."""
    import json, glob, os
    out, zones = {}, []
    for p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'street_facts', '[!d]*.json')) + glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'street_facts', 'down*.json'))):
        try: L = json.load(open(p, encoding='utf8')); assert isinstance(L, list)
        except Exception as e: say('street facts', os.path.basename(p), 'skipped:', str(e)[:80]); continue
        n = 0
        for r in L:
            if not isinstance(r, dict) or float(r.get('sure', 1) or 0) < .6: continue
            if r.get('type') and r['type'] not in TYPES: say('street facts: unknown type', r['type'], r.get('osm')); r = dict(r); r.pop('type')
            if r.get('osm'):
                if r['osm'] not in out or float(r.get('sure', 1)) > float(out[r['osm']].get('sure', 1)): out[r['osm']] = r
                n += 1
            elif r.get('zone'): z = r['zone']; z = [z[k] for k in ('x0', 'z0', 'x1', 'z1')] if isinstance(z, dict) else z; zones.append(dict(r, zone=[min(z[0], z[2]), min(z[1], z[3]), max(z[0], z[2]), max(z[1], z[3])])); n += 1
        say('street facts', os.path.basename(p), n, 'rows')
    return out, zones
def dress(r, s):
    """The looks of a street row laid over a row of numbers."""
    for k in LOOK:
        if s.get(k) is None: continue
        try: r[k] = float(s[k]) if k != 'gf' else int(s[k])
        except (TypeError, ValueError): print('street facts: not a number:', s.get('osm'), k, s[k], flush=True)   # one bad cell must not stop a bake
    if s.get('lay') in L_: r['lay'] = s['lay']; r['tile'] = {'brick': 2.1, 'board': .55, 'concrete': 5.5}.get(s['lay'], 3.)
    if s.get('lay') == 'stone': r['lay'] = 'plaster'; r['ashlar'] = 1                     # dressed blocks: fine grain, joints in the shader
    for k, v in (('col', s.get('col')), ('tint', s.get('tint')), ('col2', s.get('col2')), ('awning', s.get('awning'))):
        c = colour(v, 1.) if isinstance(v, str) else None
        if c is not None: r[k] = tuple(c if k != 'tint' else np.clip(c / max(c.max(), .05) * .9, .1, 1))
    r['where2'] = next((v for k, v in WHERE.items() if k in str(s.get('where2') or 'ground')), 0) if 'col2' in r else 0
    r['crown'] = {'cornice': 1, 'mansard': 2}.get(s.get('crown'), 0); r['balcony'] = {'all': 1, 'every2': 2, 'every3': 3}.get(s.get('balcony'), 0); r['canopy'] = bool(s.get('canopy')); return r

def kind(b, area, h, sloped):
    t = b['t']; v = t.get('building', ''); am = t.get('amenity', '')
    if v in ('house', 'detached', 'semidetached_house', 'cabin') or (v == 'residential' and area < 420 and h < 11): return 'house', 'osm'
    if v in ('garage', 'garages', 'shed', 'carport', 'barn', 'greenhouse', 'service'): return 'garage', 'osm'
    if v == 'parking' or t.get('parking') == 'multi-storey' or am == 'parking': return 'parking', 'osm'
    if v in ('roof', 'bridge', 'pavilion') or am in ('fuel', 'shelter'): return 'roof', 'osm'
    if v in ('church', 'cathedral', 'chapel', 'temple', 'religious') or 'worhip' in v or am == 'place_of_worship': return 'church', 'osm'
    if v in ('university', 'college', 'dormitory') or am == 'university': return 'university', 'osm'
    if v in ('school', 'kindergarten') or am == 'school': return 'school', 'osm'
    if v in ('hotel',) or t.get('tourism') == 'hotel': return 'hotel', 'osm'
    if v in ('apartments', 'residential', 'terrace', 'dormitory'): return 'apartments', 'osm'
    if v in ('office', 'government') or t.get('office'): return ('tower' if h > 42 else 'office'), 'osm'
    if v in ('retail', 'supermarket') or t.get('shop'): return 'retail', 'osm'
    if v in ('industrial', 'warehouse'): return 'industrial', 'osm'
    if v in ('civic', 'public', 'library', 'museum', 'theatre', 'hospital', 'fire_station', 'historic'): return 'civic', 'osm'
    if v == 'commercial': return ('tower' if h > 42 else 'office' if h > 14 else 'commercial'), 'osm'
    # nothing but size and shape
    if area < 70 and h < 5: return 'garage', 'default'
    if h > 42: return 'tower', 'default'
    if area < 380 and h < 10 and sloped > .4: return 'house', 'default'
    if h > 14: return 'office', 'default'
    if area > 900 and h < 9: return 'commercial', 'default'
    return 'plain', 'default'

def table(B, D, SH, say):
    """One row per face (a building, or a part with facts of its own). Returns rows, each volume's row, provenance."""
    rows, prov = [], []; SF, ZN = street(say); hits = 0; h1 = lambda x, y: (np.clip(((np.asarray(y) - F['z0'])).astype(int), 0, D.shape[0] - 1), np.clip(((np.asarray(x) - F['x0'])).astype(int), 0, D.shape[1] - 1))
    dem = np.asarray(geo.lidar('dem'))
    from rasterio import features; from rasterio.transform import from_origin
    for bi, b in enumerate(B):
        t = b['t']; g = b['g']; area = g.area; vs = b['vols']; ring = np.vstack([np.asarray(q.exterior.coords) for q in geoms(g)]); jj = np.clip(((ring[:, 1] - F['z0']) * 2).astype(int), 0, geo.H5 - 1); ii = np.clip(((ring[:, 0] - F['x0']) * 2).astype(int), 0, geo.W5 - 1); gr = dem[jj, ii] - 1290.; y0 = float(np.percentile(gr, 60)); b['y0'] = y0; b['ymin'] = float(gr.min())
        A = np.array([v['g'].area for v in vs]); top = [];
        for v in vs: c = v['g'].representative_point(); top.append(v['p'][0] + v['p'][1] * c.x + v['p'][2] * c.y - y0)
        top = np.array(top); sl = np.array([math.hypot(v['p'][1], v['p'][2]) > .06 for v in vs]); sloped = float((A * sl).sum() / A.sum()); o = np.argsort(top); cum = np.cumsum(A[o]) / A.sum(); H = float(max(top[o][np.searchsorted(cum, .5)], 2.)); Hmax = float(top.max()); b['H'] = H
        # roof colour: the aerial photo over each volume, lit cells only
        rc = []
        for v in vs:
            bb = v['g'].bounds; x0, z0 = math.floor(bb[0]), math.floor(bb[1]); w, h = max(1, math.ceil(bb[2]) - x0), max(1, math.ceil(bb[3]) - z0); m = features.rasterize([v['g'].buffer(-.4) if v['g'].area > 16 and not v['g'].buffer(-.4).is_empty else v['g']], (h, w), transform=from_origin(x0, z0, 1, -1), all_touched=True, dtype=np.uint8) > 0; yy, xx = np.nonzero(m); j, i = h1(xx + x0 + .5, yy + z0 + .5); q = D[j, i]; lit = ~SH[j, i]; q = q[lit] if lit.sum() > 3 else q; rc.append(np.median(q, 0) if len(q) else np.array([.2, .2, .2]))
        tagc = colour(t.get('roof:colour'))
        for v, c in zip(vs, rc): pc = colour(v['part']['t'].get('roof:colour')) if v['part'] else None; v['roof'] = pc if pc is not None else tagc if tagc is not None else np.clip(c, .02, .7); v['roofsrc'] = 'osm' if pc is not None or tagc is not None else 'aerial'
        ty, src = kind(b, area, Hmax if Hmax > 42 else H, sloped); ph = BY_NAME.get(t.get('name', '')); base = dict(TYPES[ph['type']] if ph and 'type' in ph else TYPES[ty]); ty = ph['type'] if ph and 'type' in ph else ty
        sf = SF.get('%s/%s' % b['id']); c0 = g.centroid; zr = None
        if sf is None and ty == 'house' and ZN: zz = [z for z in ZN if z['zone'][0] <= c0.x <= z['zone'][2] and z['zone'][1] <= c0.y <= z['zone'][3]]; w = np.cumsum([float(z.get('share', 1)) for z in zz]); zr = zz[int(np.searchsorted(w, (abs(c0.x * 7.31 + c0.y * 3.17) % 1) * w[-1]))] if zz else None
        if sf and sf.get('type') and ty != 'roof': ty = sf['type']; base = dict(TYPES[ty])
        hits += sf is not None; b['street'] = sf; keys = {}
        for v in vs:
            pt = v['part']['t'] if v['part'] else {}; k = (pt.get('building:colour'), pt.get('building:material'), pt.get('building:levels') if v['part'] else None)
            if k not in keys:
                r = dict(base); p = dict(id='%s/%s' % b['id'], name=t.get('name', ''), type=ty, height='lidar', roof='', levels='default', colour='default', facade='type default' if src == 'default' else 'type (osm)')
                lv = shape.lvl(pt, 'building:levels'); own = lv is not None; mn = shape.lvl(pt, 'building:min_level') or 0
                if lv is None: lv = shape.lvl(t, 'building:levels')
                hh = (float(np.mean([top[q] for q in range(len(vs)) if vs[q]['part'] is v['part']])) if own else Hmax if ty in ('tower', 'office', 'hotel', 'apartments') else H)
                if lv and lv >= 1 and hh > 2:
                    st = hh / (lv + (.45 if sloped > .5 else 0.))
                    if 2.35 < st < 7.5: r['st'] = st; p['levels'] = 'osm'
                if p['levels'] != 'osm':
                    n = max(1, round((hh - (1.2 if sloped > .5 else .6)) / r['st'])); st = (hh - (.5 if sloped <= .5 else 1.)) / n
                    if 2.3 < st < 8: r['st'] = st
                    p['levels'] = 'lidar height / type'
                m = pt.get('building:material') or t.get('building:material'); c = colour(pt.get('building:colour')); c = c if c is not None else colour(t.get('building:colour'))
                if m in MAT:
                    c0, lay, tile = MAT[m]; r['lay'], r['tile'] = lay, tile; r['col'] = c0; p['facade'] = 'material (osm)'; p['colour'] = 'material (osm)'
                    if m == 'glass': r.update(bay=1.6, w=.94, h=.84, sill=.08, rev=.06, mir=.27, frame=.06, tint=(.55, .72, .8))
                if c is not None:
                    p['colour'] = 'osm'
                    if m == 'glass': v_ = c / max(c.max(), .05); r['tint'] = tuple(np.clip(.25 + .75 * v_, .2, 1)); r['col'] = tuple(c * .6)
                    else: r['col'] = tuple(c)
                if ph:
                    r.update({k_: q for k_, q in ph.items() if k_ not in ('type', 'levels')}); p['facade'] = 'photo'; p['colour'] = 'photo' if 'col' in ph else p['colour']
                    if 'levels' in ph and p['levels'] != 'osm': r['st'] = Hmax / ph['levels']; p['levels'] = 'photo'
                s_ = sf or zr
                if s_:
                    glassy = m == 'glass' and s_.get('lay') not in (None, 'metal'); keep = {q: r[q] for q in ('col', 'lay', 'tile', 'bay', 'w', 'h', 'sill', 'mir', 'frame')}; dress(r, s_)
                    if glassy: r.update(keep)                                        # a part the map says is glass stays glass
                    if sf: p['facade'] = 'street video'
                    else: p['facade'] = 'street video (its neighbourhood)'
                    if s_.get('col') and not glassy: p['colour'] = p['facade']
                    if s_.get('levels') and sf: r['st'] = Hmax / max(1, float(s_['levels'])); p['levels'] = 'street video'
                if 'default' in p['colour']: cc = b['g'].centroid; r['col'] = tuple(np.array(r['col']) * (.82 + .3 * (abs(cc.x * 3.71 + cc.y * 5.13) % 1)))    # the same plain colour, but not one and the same paint
                r['own'] = p['levels'] in ('osm', 'street video', 'photo'); keys[k] = len(rows); r['H'] = Hmax; r['y0'] = y0; r['b'] = bi; r['type'] = ty; rows.append(r); prov.append(p)
            v['row'] = keys[k]; prov[v['row']]['roof'] = v['roofsrc']
        b['type'] = ty; b['blindp'] = b['blind']
        if b['blind']:
            for k in keys.values(): prov[k]['height'] = 'lidar (roof hidden by trees: lower canopy)'
    say('buildings with street facts', hits, 'of', len(SF)); return rows, prov

SHOPS = ('restaurant', 'cafe', 'fast_food', 'bar', 'pub', 'bank', 'pharmacy', 'ice_cream', 'cinema', 'theatre', 'clinic', 'dentist', 'veterinary', 'studio', 'nightclub', 'events_venue', 'music_school', 'food_court', 'post_office', 'social_centre')
def names(B, say):
    """Real names at their real places: [(text, building, x, z, how much it is a shop)]."""
    out = []; seen = set(); T = STRtree([b['g'] for b in B])
    for e in geo.elements('places'):
        t = e['tags']; n = t.get('name'); shop = bool(t.get('shop')) or t.get('amenity') in SHOPS or bool(t.get('office')) or t.get('tourism') in ('hotel', 'museum', 'gallery', 'hostel') or bool(t.get('leisure') in ('fitness_centre',))
        if not n or not shop or t.get('shop') == 'vacant': continue
        lv = str(t.get('level', '0')).split(';')[0]
        if lv not in ('0', '1') or t.get('level') == '1' and t.get('shop') is None: continue
        x, z = geo.spot(e)
        if (n, round(x / 25), round(z / 25)) in seen: continue
        seen.add((n, round(x / 25), round(z / 25))); P = Point(x, z); c = [(B[k]['g'].distance(P), k) for k in T.query(P.buffer(6))]
        if c and min(c)[0] < 5: out.append((n, min(c)[1], x, z, 1))
    for k, b in enumerate(B):
        n = b['t'].get('name')
        if n and b['type'] not in ('house', 'garage', 'roof') and not any(o[0] == n and o[1] == k for o in out): c = b['g'].centroid; out.append((n, k, c.x, c.y, 0))
    for k, b in enumerate(B):
        S = (b.get('street') or {}).get('signs') or []
        if S: out = [o for o in out if o[1] != k or not any(o[0].lower() in str(q.get('text', '')).lower() or str(q.get('text', '')).lower() in o[0].lower() for q in S)]; c = b['g'].centroid; out += [(str(q['text']), k, c.x, c.y, 2, q) for q in S if q.get('text')]
    say('names', len(out), 'of them shops', sum(o[4] == 1 for o in out), 'read from the street', sum(o[4] == 2 for o in out)); return out

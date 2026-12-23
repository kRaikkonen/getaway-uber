# docs/landmarks.json: the buildings another workshop models by hand, with what is known of their place.
import json, math, numpy as np, geo, layout as Y
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
# id, words of the OSM name, main front (compass degrees the front looks to; from the photographs and the street), photo folder
WANT = [('salt_lake_temple', 'Salt Lake Temple', 90), ('tabernacle', 'Salt Lake Tabernacle', 90), ('assembly_hall', 'Assembly Hall', 0), ('church_office', 'Church Office Building', 0), ('church_admin', 'Church Administration Building', 180), ('joseph_smith_memorial', 'Joseph Smith Memorial Building', 270), ('eagle_gate', 'Eagle Gate', 180),
        ('city_county', 'Salt Lake City and County Building', 0), ('main_library', 'Salt Lake City Public Library', 270), ('matheson', 'Scott M. Matheson Courthouse', 90), ('moss_courthouse', 'Orrin G. Hatch United States Courthouse', 0), ('wells_fargo', 'Wells Fargo Center', 270), ('one_utah', 'One Utah Center', 180), ('walker_center', 'Walker Center', 270),
        ('kearns', 'Kearns Building', 90), ('clift', 'Clift Building', 90), ('judge', 'Judge Building', 270), ('boston', 'Boston Building', 270), ('newhouse', 'Newhouse Building', 270), ('american_towers', 'American Towers', 90), ('monaco', 'Kimpton Hotel Monaco Salt Lake City', 90), ('tower_222', '222 Main', 90), ('tower_111', '111 Main', 270), ('eccles_theater', 'Eccles Theater', 270),
        ('madeleine', 'The Cathedral of the Madeleine', 180), ('kingsbury', 'Kingsbury Hall', 180), ('park_building', 'Park Building', 270), ('rice_eccles', 'Rice-Eccles Stadium', 270), ('city_creek', 'City Creek Center', 270), ('capitol', 'Utah State Capitol', 180), ('beehive_house', 'Beehive House', 180), ('lion_house', 'Lion House', 180), ('masonic_temple', 'Salt Lake Masonic Temple', 0), ('abravanel', 'Abravanel Hall', 90)]
def run(say=print):
    rows = [(e, geo.area(e)) for n in ('buildings', 'land', 'places') for e in geo.elements(n) if e['type'] != 'node' and e.get('tags', {}).get('name')]; dem = geo.lidar('dem'); dsm = geo.lidar('dsm'); H = Y.far_height; base = json.load(open(Y.R.ROOT + '/public/city/city.json', encoding='utf8'))['base']; out = []
    parts = [(e, geo.area(e)) for e in geo.elements('buildings') if 'building:part' in e['tags']]; parts = [(e, p) for e, p in parts if p is not None]
    for id_, name, face in WANT:
        hit = {}; 
        for e, p in rows:
            t = e['tags']; names = [t.get(k, '') for k in ('name', 'official_name', 'alt_name', 'old_name', 'short_name')]
            if p is not None and ('building' in t or 'leisure' in t) and any(name.lower() == n.lower() or (name.lower() in n.lower() and len(n) < len(name) + 25 and id_ not in ('eagle_gate', 'assembly_hall', 'boston')) for n in names): hit[(e['type'], e['id'])] = (e, p)
        if not hit: say('  not found:', name); continue
        u = unary_union([p for _, p in hit.values()]); c = u.centroid; x, z = c.x, c.y; i, j = int((x - Y.F['x0']) * 2), int((z - Y.F['z0']) * 2)
        if not (0 <= i < geo.W5 and 0 <= j < geo.H5): say('  outside:', name, round(x), round(z)); continue
        sub = [f"{e['type']}/{e['id']}" for e, p in parts if u.buffer(1).contains(p.representative_point())]; b = u.bounds; q = dsm[int((b[1] - Y.F['z0']) * 2):int((b[3] - Y.F['z0']) * 2), int((b[0] - Y.F['x0']) * 2):int((b[2] - Y.F['x0']) * 2)]
        if not q.size: say('  outside:', name); continue
        import shapely; xs, zs = np.meshgrid(Y.F['x0'] + (int((b[0] - Y.F['x0']) * 2) + np.arange(q.shape[1]) + .5) / 2, Y.F['z0'] + (int((b[1] - Y.F['z0']) * 2) + np.arange(q.shape[0]) + .5) / 2); q = q[shapely.contains_xy(u, xs, zs)]
        g = max(geo_polys(u), key=lambda p: p.area); ring = [[round(a, 2), round(b2, 2)] for a, b2 in np.asarray(g.exterior.coords)[:-1]]; edge = [float(dem[int((b2 - Y.F['z0']) * 2), int((a - Y.F['x0']) * 2)]) for a, b2 in ring if 0 <= int((b2 - Y.F['z0']) * 2) < geo.H5 and 0 <= int((a - Y.F['x0']) * 2) < geo.W5]
        out.append(dict(id=id_, name=name, osm=[f'{a}/{b2}' for a, b2 in hit], parts=sub, x=round(x, 2), z=round(z, 2), y=round(min(edge) - base, 2), y_front=round(max(edge) - base, 2), top_y=round(float(q.max()) - base, 2), heading=round(math.radians(face), 4), footprint=ring, others=[[[round(a, 2), round(b2, 2)] for a, b2 in np.asarray(p.exterior.coords)[:-1]] for p in geo_polys(u) if p is not g], photos=f'D:/rally/geodata/slc/photos/{id_}'))
    json.dump(out, open(Y.R.ROOT + '/docs/landmarks.json', 'w'), indent=1); say(len(out), 'landmarks', [(o['id'], o['osm'], round(o['top_y'] - o['y'], 1), len(o['parts'])) for o in out]); return out
def geo_polys(u): return Y.geoms(u)
if __name__ == '__main__': run()

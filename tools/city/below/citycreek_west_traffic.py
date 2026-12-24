"""West Temple between South Temple and 100 South: the game's own cars drove down its middle, into the ramp of City Creek Center and through the planter.
Edge 148 of the street graph (both ways) becomes: 148 = its northern end, both ways; and at the end of the lists two nodes, the southern end (both ways) and
between them one roadway each way, west and east of the ramp (OpenStreetMap has them so too: ways 152356342 / 1304298639 southbound at x -2025.9, 1171486246
northbound at x -2012.6). The inner lanes run where the middle of OSM's lanes is, the edges of the roadways lie on the kerbs. No number of an old edge or node changes.
The two roadways count as small streets: three main roads at a node would get traffic lights that are not there.
Safe to run again.   /d/rally/geo/.venv python -X utf8 tools/city/below/citycreek_west_traffic.py    then node ... tools/city/lanes.ts"""
import os, json, gzip, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); DIRS = ['public/city/', 'tools/city/.cache_east/ready_525/']
C = json.load(open(DIRS[0] + 'city.json', encoding='utf8')); assert C == json.load(open(DIRS[1] + 'city.json', encoding='utf8')); N, E = C['graph']['nodes'], C['graph']['edges']; e = E[148]
if e['n'] != 'West Temple' or [round(v) for v in e['p']] != [-2021, -572, -2019, -328]: print('edge 148 is not the whole block (already split?): nothing done'); raise SystemExit
F, HS = C['fields'], C['heightScale']; b = gzip.open(DIRS[0] + 'city.bin').read(); o, n = C['bin']['height']; H = np.cumsum(np.cumsum(np.frombuffer(b[o:o + 2 * n], '<u2').reshape(-1, F['w2']).astype(np.int64), 1), 0) & 65535
y = lambda x, z: round(float(H[int((z - F['z0']) / 2), int((x - F['x0']) / 2)] * HS), 2)
(ax, az), (bx, bz) = e['p'][:2], e['p'][2:]; mid = lambda z: ax + (bx - ax) * (z - az) / (bz - az)                  # the middle of the street
ZN, ZS = -537.5, -362.; n1, n2 = len(N), len(N) + 1; N += [[round(mid(z), 2), y(mid(z), z), z] for z in (ZN, ZS)]
way = lambda off, w, zs: dict(w=w, l=2, o=1, t='residential', n=e['n'], s=1, p=[round(v, 2) for z, k in zs for v in (mid(z) + off * k, z)])
south = dict(a=n1, b=n2, **way(-7.75, 10., [(ZN, 0), (ZN + 9, .45), (ZN + 22, 1), (ZS - 22, 1), (ZS - 9, .45), (ZS, 0)]))
north = dict(a=n2, b=n1, **way(9.35, 9., [(ZS, 0), (ZS - 9, .45), (ZS - 22, 1), (ZN + 22, 1), (ZN + 9, .45), (ZN, 0)]))
E.append(dict(e, a=n2, p=[round(mid(ZS), 2), ZS, bx, bz])); E += [south, north]; e['b'] = n1; e['p'] = [ax, az, round(mid(ZN), 2), ZN]
for D in DIRS: open(D + 'city.json', 'w', encoding='utf8', newline='\n').write(json.dumps(C, ensure_ascii=False, separators=(',', ':')))
print('nodes', n1, n2, N[n1:], 'edges 148 and', len(E) - 3, 'to', len(E) - 1); [print(q) for q in [e] + E[-3:]]

"""The green of the median north of City Creek Center's west ramp (its walls and soil: tools/landmarks/defs/ccc_west_ramp.py): two trees and two big bushes
measured in the lidar's surface (place, height, width), and low shrubs over the rest of the soil, as the aerial photo and three pictures of Nordstrom on Wikimedia
Commons show them (spacing by rule, seeded). The city's tree list had left these trees out: they stand in the middle of the roadway.
Shrubs: street_facts/citycreek_median.json and into public/city/dressing.json (run again after dressing.py). Trees: at the end of treesat.bin.gz, both folders.
Safe to run again.   /d/rally/geo/.venv python -X utf8 tools/city/below/citycreek_west_median.py"""
import os, json, gzip, random, numpy as np
from shapely.geometry import Polygon, Point
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
SOIL = Polygon([(-2022.5, -462.4), (-2014.2, -462.4), (-2014.9, -464.8), (-2016.8, -470.4), (-2018.9, -476.5), (-2020.5, -480.5), (-2021.6, -483.0), (-2022.5, -483.0)])
TREES = [(-2020.3, -474.6, 8.6, 3.1, .42, 1.1), (-2020.6, -469.3, 9.1, 3.4, .30, 4.0)]          # x, z, height, crown radius (lidar), colour and turn (free)
r = random.Random(11); s = [-20209, -4632, 29, 0, -20169, -4643, 29, 0]; have = [(-2020.9, -463.2, 1.7), (-2016.9, -464.3, 1.7)]
z = -462.9
while z > -483:
    x = -2022.2
    while x < -2013.6:
        a, b = x + r.uniform(-.2, .2), z + r.uniform(-.2, .2); x += .95
        if SOIL.buffer(-.3).contains(Point(a, b)) and all((a - u) ** 2 + (b - v) ** 2 > w * w for u, v, w in have) and r.random() < .72: s += [round(a * 10), round(b * 10), r.randint(6, 10), 0 if r.random() < .7 else 2]
    z -= .95
rows = [dict(kind='greens', p=[[-2020, -470]], s=s, up=.3, note='citycreek_median')]; json.dump(rows, open('tools/city/street_facts/citycreek_median.json', 'w'), separators=(',', ':'))
f = 'public/city/dressing.json'; t = open(f, encoding='utf8').read(); D = [q for q in json.loads(t) if q.get('note') != 'citycreek_median'] + rows
open(f, 'w', encoding='utf8', newline='\n').write(json.dumps(D, ensure_ascii='\\u' in t, separators=(',', ':') if '": ' not in t[:3000] else (', ', ': '))); print(len(s) // 4, 'shrubs,', len(D), 'rows')
C = json.load(open('public/city/city.json', encoding='utf8')); F = C['fields']; G = np.fromfile('public/city/ground.r16', '<u2').reshape(F['h2'], F['w2']) / 100.; xs = json.load(open('public/city/outskirts.json', encoding='utf8')).get('treeScale', 14)
for d in ('public/city/', 'tools/city/.cache_east/ready_525/'):
    T = np.cumsum(np.frombuffer(gzip.decompress(open(d + 'treesat.bin.gz', 'rb').read()), '<u2').reshape(8, -1).astype(np.int64), 1) & 65535; X, Z = T[0] / xs - 2200, T[2] / 28 - 1000; new = []
    keep = np.ones(T.shape[1], bool)
    for x, z, h, w, hue, turn in TREES:
        keep &= ~((abs(X - x) < .6) & (abs(Z - z) < .6)); y = G[int((z - F['z0']) / 2), int((x - F['x0']) / 2)] + .3; new.append([round((x + 2200) * xs), round(y * 100), round((z + 1000) * 28), round(h * 100), round(w * 1000), round(hue * 1000), round(turn * 1000), 0])
    T = np.hstack([T[:, keep], np.array(new).T]); open(d + 'treesat.bin.gz', 'wb').write(gzip.compress(np.diff(T, axis=1, prepend=0).astype('<u2').tobytes(), 9, mtime=0)); print(d, T.shape[1], 'trees,', int((~keep).sum()), 'replaced')

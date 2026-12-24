"""The lower storey of Smith's parking deck (500 East, x -551.4..-488.2, z 455.1..527): the survey sees only the roof, and the ground under it was made up as a slope between its edges.
In the height field (2 m) it becomes a level floor at the height of the car park south of it, so that one can drive in. Near the other three sides the old bank stays, behind the inner walls of the
model. Rerun after a bake.   /d/rally/geo/.venv python -X utf8 tools/city/deck_floor.py"""
import sys, gzip, shutil, numpy as np
sys.path.insert(0, 'tools/city')
from layout import F, W2
f = 'public/city/ground.r16'
a = np.fromfile(f, '<u2'); W = W2; g = a.reshape(-1, W).astype(float) / 100
at = lambda x, z: ((x - F['x0']) / 2 - .5, (z - F['z0']) / 2 - .5); print('grid', g.shape, F, 'ground at -520,540:', g[int(round(at(0, 540)[1])), int(round(at(-520, 0)[0]))])
X = F['x0'] + (np.arange(W) + .5) * 2; Z = F['z0'] + (np.arange(g.shape[0]) + .5) * 2; FL = 15.62; j1 = int(np.argmin(abs(Z - 528)))
for i in np.nonzero((X > -549) & (X < -490.4))[0]:
    for j in np.nonzero((Z > 457.6) & (Z < 528))[0]: t = min(1., max(0., (527.5 - Z[j]) / 5)); g[j, i] = g[j1, i] * (1 - t) + FL * t
b = np.round(g * 100).astype('<u2').tobytes(); print('cells changed', int((np.frombuffer(b, '<u2') != a).sum()))
for d in ('public/city/', 'tools/city/.cache_east/ready_525/'): open(d + 'ground.r16', 'wb').write(b); open(d + 'ground.r16.gz', 'wb').write(gzip.compress(b, 9, mtime=0))
# the same floor in the height field the game drives on (city.bin, 'height': whole numbers times heightScale, each kept as the difference to its neighbours)
import json
for d in ('public/city/', 'tools/city/.cache_east/ready_525/'):
    J = json.load(open(d + 'city.json', encoding='utf8')); b = bytearray(gzip.open(d + 'city.bin').read()); o, n = J['bin']['height']; hs = J['heightScale']; e = np.frombuffer(bytes(b[o:o + n * 2]), '<u2').reshape(-1, W); assert J['delta']
    h = (np.cumsum(np.cumsum(e.astype(np.int64), 1), 0) & 65535); old = h.copy()
    for i in np.nonzero((X > -549) & (X < -490.4))[0]:
        for j in np.nonzero((Z > 457.6) & (Z < 528))[0]: t = min(1., max(0., (527.5 - Z[j]) / 5)); h[j, i] = round((h[j1, i] * hs * (1 - t) + FL * t) / hs)
    k = np.diff(np.diff(h, axis=0, prepend=0), axis=1, prepend=0); b[o:o + n * 2] = (k & 65535).astype('<u2').tobytes(); open(d + 'city.bin', 'wb').write(gzip.compress(bytes(b), 9, mtime=0))
    q = (int((540 - F['z0']) / 2), int((-520 - F['x0']) / 2)); print(d, 'cells', int((h != old).sum()), 'at -520,540:', round(old[q] * hs, 2), 'largest fall', round((old - h).max() * hs, 2))

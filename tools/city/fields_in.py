# roofs.r16: what stands where, 1 m, from the volumes of shape.py; also handed to skyvis.py
import numpy as np, os, gzip
import layout as Y, geo
from layout import F, W1, H1, geoms
from shapely.ops import unary_union
def run(st, OUT, TMP, say):
    g = st['g']; X, Z = Y.grid(1); ground = Y.bil(g, X.ravel(), Z.ravel()).reshape(H1, W1); M = np.asarray(np.load(geo.C + 'model.npy', mmap_mode='r')).reshape(H1, 2, W1, 2); m = np.where(np.isnan(M), -1e9, M).max((1, 3)) - 1.
    # canopies, passages through houses and skybridges are open below: their lamps must reach their own floor
    op = [p for b in st['B'] if b['type'] == 'roof' for p in geoms(b['g'])] + [p for b in st['B'] for v in b['vols'] if v['up'] and v['up'] > 2.2 for p in geoms(v['g'])] + geoms(st['passages']); m[Y.raster(op)] = -1e9
    m[Y.raster(geoms(st['down']))] = -1e9                      # pulled down since the lidar: no shadow and no dark ground from it any more (exact.changed)
    roof = np.maximum(np.where(m > ground + 1.5, m, -1e9), np.round(ground * 10) / 10).astype(np.float32); np.round(roof * 100).clip(0, 65535).astype('<u2').tofile(OUT + 'roofs.r16'); [open(OUT + n + '.gz', 'wb').write(gzip.compress(b'DXZ2' + np.array([w, h], '<u4').tobytes() + Y.dxz(np.fromfile(OUT + n, '<u2').reshape(h, w)).astype('<i2').tobytes(), 9, mtime=0)) for n, w, h in (('roofs.r16', W1, H1), ('ground.r16', g.shape[1], g.shape[0]))]
    np.save(TMP + 'roof.npy', roof); np.save(TMP + 'ground.npy', g.astype(np.float32)); say('roofs', roof.max(), 'share built', round(float((roof > ground + 1.5).mean()), 3))

"""Do the elevation sources agree? City ground (lidar) against the 8 m model at the edge, the rally road against it in the canyon."""
import sys, json, gzip, numpy as np
sys.path.insert(0, 'D:/rally/Getaway/tools/region'); import build as R
b = gzip.decompress(open(R.ROOT + '/public/city/city.bin', 'rb').read()); j = R.CITY; f = j['fields']; o, n = j['bin']['height']
H = np.frombuffer(b, '<u2', n, o).reshape(f['h2'], f['w2']); H = np.cumsum(np.cumsum(H.astype(np.int64), 0), 1) % 65536 * j['heightScale']       # sent as differences
x = np.arange(f['x0'] + 41, f['x0'] + f['w1'] - 40, 20.)
for z in (-880., 0., 900.):
    c = H[int((z - f['z0']) / 2), ((x - f['x0']) / 2).astype(int)]; d = c - R.dem(x, np.full_like(x, z)); print('city minus 8 m model at z', z, 'median', round(float(np.median(d)), 2), 'p5/p95', np.percentile(d, [5, 95]).round(2))
r = np.load(R.ROOT + '/tools/region/out/rally.npy')[::25]; d = r[:, 1] - R.BASE - R.dem(r[:, 0], r[:, 2]); print('rally road minus 8 m model: median', round(float(np.median(d)), 2), 'p5/p95', np.percentile(d, [5, 95]).round(2))

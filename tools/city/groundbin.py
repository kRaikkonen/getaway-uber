# Reads the drawn ground (ground.bin, as tools/city/mesh.py writes it and src/city/ground.ts reads it):
#   read(folder) -> dict(x, z [m], y [m above the city's ground], tri [k, 3], mat [n, 4], g: the entry of scene.json)
import json, gzip, numpy as np

def read(folder):
    g = json.load(open(folder + '/scene.json', encoding='utf8'))['ground']; b = open(folder + '/ground.bin', 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; n, m, T = g['n'], g['tri'] * 3, g['roads'][0] * g['roads'][1] * 16
    mat = np.frombuffer(b, np.uint8, n * 4, n * 14 + m * 4 + T).reshape(-1, 4)
    if g.get('enc') != 2:
        x, z, i = [np.cumsum(np.frombuffer(b, '<i4', c, o).astype(np.int64)) for c, o in ((n, 0), (n, n * 4), (m, n * 8))]; dy = np.frombuffer(b, '<i2', n, n * 12 + m * 4 + T)
    else:
        def un(c, w, o): q = np.frombuffer(np.frombuffer(b, np.uint8, c * w, o).reshape(w, c).T.tobytes(), f'<u{w}').astype(np.int64); return (q >> 1) ^ -(q & 1)
        x, z = np.cumsum(un(n, 4, 0)), np.cumsum(un(n, 4, n * 4)); q = un(m, 4, n * 8); i = np.zeros(m, np.int64); h = -1
        new = q == 0; hi = np.cumsum(new) - 1; i = np.where(new, hi, hi + 1 - q); dy = un(n, 2, n * 12 + m * 4 + T)       # a new vertex is always the next one
    return dict(x=x * .01, z=z * .01, y=dy * .001, tri=i.reshape(-1, 3), mat=mat, g=g)

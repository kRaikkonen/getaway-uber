"""The land beyond the city, finer than far.py made it: rings of the real 10 m heights with the satellite photo and the slopes, once for desktops
(ridge_hi) and once for phones (ridge). Snow lies on it as in the user's photographs of the Wasatch in winter: from about 1900 m, lower on the
sides that look away from the sun and in the gullies, not on faces too steep to hold it, thin where the woods stand.
Heights only (decimetres, uint16, row by row differences): src/city/far.ts knows directions and rings from the small header. python tools/city/ridge.py"""
import sys, os, gzip, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import layout as Y, far as OLD
Image.MAX_IMAGE_PIXELS = None
OUT = 'public/city/'; H = Y.far_height(); BASE = 1291.
old = np.frombuffer(gzip.decompress(open(OUT + 'far.bin', 'rb').read()), '<f4').reshape(-1, 449, 3)
rng = np.random.default_rng(3)
def noise(x, z, size, k):
    g = np.random.default_rng(k).standard_normal((512, 512)); return ndi.map_coordinates(g, [(z / size) % 512, (x / size) % 512], order=1, mode='grid-wrap')
def rings(step, near):
    o = [v for v in OLD.OFF if v <= 1870]; 
    if near > 1: o = sorted(o + [(a + b) / 2 for a, b in zip(o, o[1:]) if a >= 100])
    while o[-1] < 15000: o.append(o[-1] + step * (.5 + .5 * min(1, o[-1] / 5000)))
    while o[-1] < 27000: o.append(o[-1] + step * 3 * (1 + (o[-1] - 15000) / 8000))
    return np.array(o)
def smooth(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
gx = ndi.sobel(H, axis=1) / 80; gz = -ndi.sobel(H, axis=0) / 80              # row 0 lies south: z grows southward
l = 1 / np.sqrt(1 + gx * gx + gz * gz); NX, NY, NZ = -gx * l, l, -gz * l
hollow = np.clip((ndi.gaussian_filter(H, 6) - H) / 14, -1, 1); wide = np.clip((ndi.gaussian_filter(H, 22) - H) / 90, -1, 1)
sat = Image.open(Y.FAR + 'far_sat.jpg').convert('RGB'); n = sat.size[0]; S = np.asarray(sat)
def at(g, e, nn, order=1): return ndi.map_coordinates(g, [(nn - 4520960 + 20480) / 10, (e - 441344 + 20480) / 10], order=order, mode='nearest')
def make(name, M, step, near, W, Q, q):
    OFF = rings(step, near); rows = len(OFF); th = OLD.angles(M); R = OLD.edge(th)[None] + OFF[:, None]; X = OLD.CX + np.sin(th)[None] * R; Z = OLD.CZ - np.cos(th)[None] * R
    e, nn = Y.to_utm(X.ravel(), Z.ravel()); y = (at(H, e, nn) - BASE).reshape(X.shape)
    # near the city as it was (its own ground blends into the open country's)
    r0 = np.interp(np.minimum(OFF, 1500), OLD.OFF, np.arange(len(OLD.OFF))); c0 = np.linspace(0, 448, M); o = ndi.map_coordinates(old[..., 1], np.meshgrid(r0, c0, indexing='ij'), order=1); k = smooth(OFF, 300, 1400)[:, None]; y = o * (1 - k) + y * k
    q0 = np.round((y + 200) * 10).clip(0, 65535).astype(np.int64); d = np.diff(q0, axis=0, prepend=0).astype('<i2').astype('<u2'); d[0] = q0[0]
    head = json.dumps(dict(m=M, rows=rows, off=[round(float(v), 1) for v in OFF], th=[round(float(v), 5) for v in th], cx=OLD.CX, cz=OLD.CZ), separators=(',', ':')).encode(); head += b' ' * (-(len(head) + 4) % 4)
    raw = np.uint32(len(head)).tobytes() + head + d.tobytes(); open(OUT + name + '.bin', 'wb').write(gzip.compress(raw, 9, mtime=0))
    # the maps, a texel for every direction and share of the rings
    t = OLD.angles(W + 1); t = (t[:-1] + t[1:]) / 2; s = (np.arange(Q) + .5) / Q * (rows - 1); of = np.interp(s, np.arange(rows), OFF); r = OLD.edge(t)[None] + of[:, None]; x = OLD.CX + np.sin(t)[None] * r; z = OLD.CZ - np.cos(t)[None] * r; e, nn = Y.to_utm(x.ravel(), z.ravel())
    u = (e - 441344 + 20480) / 40960 * n - .5; w = (1 - (nn - 4520960 + 20480) / 40960) * n - .5; foot = np.clip(np.hypot(np.gradient(x, axis=1), np.gradient(z, axis=1)) / 2.5, 1, 8).ravel(); col = np.zeros((W * Q, 3), np.float32)
    J = ((-.33, -.33), (.33, -.33), (-.33, .33), (.33, .33))
    for a, b in J: c = S[np.clip(w + b * foot, 0, n - 1).astype(np.int32), np.clip(u + a * foot, 0, n - 1).astype(np.int32)].astype(np.float32) / 255; col += np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) / len(J)
    lum = col @ np.array([.2126, .7152, .0722], np.float32); m = lum.mean(); green = np.clip((col[:, 1] - np.maximum(col[:, 0], col[:, 2])) / (lum + 1e-3) * 6, 0, 1); dark = np.clip(1.15 - lum / m, 0, 1)
    h = at(H, e, nn); nx, ny, nz, hol, big = (at(g, e, nn) for g in (NX, NY, NZ, hollow, wide)); xr, zr = x.ravel(), z.ravel()
    # leafless oak and grass below: brown with violet in it, conifers dark green-grey, rock as photographed
    c = lum[:, None] + (col - lum[:, None]) * .8; brush = green * (1 - smooth(dark, .45, .8)); c = c * (1 - brush[:, None] * .85) + np.array([1.2, .93, .82]) * lum[:, None] * brush[:, None] * .85; c = .115 * np.clip(c / m, 0, None) ** 1.25
    # snow
    north = -nz * .8 + nx * .45; line = 1985 - 420 * north + 95 * noise(xr, zr, 330, 1) + 70 * noise(xr, zr, 95, 2) - 190 * hol - 60 * big; depth = smooth(h, line - 90, line + 260); hold = smooth(ny, .56, .74); woods = smooth(dark, .35, .75) * (1 - smooth(h, 2650, 2950))
    snow = depth * (.25 + .75 * hold) * (1 - .62 * woods) * (1 - .35 * np.clip(-hol, 0, 1) * (1 - smooth(h, 2300, 2800))); snow = np.clip(snow * 1.12, 0, 1)[:, None]; c = c * (1 - snow) + np.array([.80, .83, .88]) * snow
    srgb = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055); Image.fromarray((srgb.reshape(Q, W, 3).clip(0, 1) * 255 + .5).astype(np.uint8)).save(OUT + f'tex/{name}.jpg', quality=q, subsampling=0 if W > 5000 else 2)
    occ = np.clip(.62 - .22 * hol - .30 * big, 0, 1); N = np.stack([nx * .5 + .5, nz * .5 + .5, occ], -1).reshape(Q, W, 3)
    Image.fromarray((N * 255 + .5).astype(np.uint8)).save(OUT + f'tex/{name}_n.jpg', quality=88, subsampling=0)
    print(name, 'rings', rows, 'points', M * rows, 'triangles', 2 * (M - 1) * (rows - 1), {f: os.path.getsize(OUT + f) // 1024 for f in (name + '.bin', f'tex/{name}.jpg', f'tex/{name}_n.jpg')}, 'KB')
make('ridge', 641, 330, 1, 2048, 512, 84)
make('ridge_hi', 1601, 85, 2, 8192, 1536, 84)

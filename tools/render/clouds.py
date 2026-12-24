"""The clouds of the fair sky, without its blue: public/render/sky_clouds.jpg out of the sky photograph (tools/render/sky_day.jpg).
Red: how much cumulus stands there; green: how brightly it is lit; blue: high thin cloud (made here, streaks on a plane 8 km up).
The blue itself is a gradient in render/sky.ts, measured on photographs of the city: the photograph's own was grey and full of JPEG blocks once lifted.
Same projection as before: 360 degrees across, elevation 90 * (1 - row) ** (1 / 0.637)."""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_fill_holes, gaussian_filter, label, map_coordinates
W, H = 4096, 1024
im = np.asarray(Image.open('tools/render/sky_day.jpg').convert('RGB')).astype(np.float32) / 255
x = im ** 2.2; L = x / np.maximum(1 - x, .02); lum = L @ np.array([.2126, .7152, .0722], np.float32)
blur = lambda a, s: gaussian_filter(a, s, mode=('nearest', 'wrap'))
C = np.stack([blur(L[..., k], 3.) for k in range(3)], -1); sat = (C[..., 2] - C[..., 0]) / np.maximum(C[..., 2], 1e-3)          # the colour is only known in blocks of 8
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
rough = 1 - ss(.34, .54, sat); el = 90 * (1 - (np.arange(H) + .5) / H) ** (1 / .637)
# the brightness of the blue round about, where there is no cloud; what is brighter than it is cloud, with the sharp edge of the brightness
w = (1 - rough) ** 2 + 1e-4; sky = blur(lum * w, 70) / blur(w, 70); body = ss(.55, .97, blur(rough, 7)); edge = ss(1.04, 2.7, lum / sky) * ss(.03, .5, blur(rough, 5)); cover = np.maximum(edge, body); cover = np.maximum(cover, blur((binary_fill_holes(binary_closing(cover > .4, iterations=9)) & ~(cover > .4)).astype(np.float32), 3.))
low = ss(2., 6., el)[:, None]; cover *= low                                                       # the haze band at the bottom belongs to the gradient
# light on the clouds: 0 their grey undersides, 1 in full sun
light = np.clip((np.log(np.maximum(lum, .02)) - np.log(.30)) / (np.log(1.7) - np.log(.30)), 0, 1)
# the great clouds overhead go: they stood soft and grey over half the sky (whole ones, whatever reaches higher than 13 degrees)
lab, n = label(np.concatenate([cover > .12] * 2, 1)); lab = lab[:, W // 2:W // 2 + W]; lab = np.roll(lab, W // 2, 1); top = np.zeros(n + 1); np.maximum.at(top, lab.ravel(), np.repeat(el, W)); size = np.bincount(lab.ravel(), minlength=n + 1)
gone = (top > 13) | (size < 60); gone[0] = False; cover *= 1 - np.clip(blur(gone[lab].astype(np.float32), 2.) * 1.6, 0, 1)
# ---- cirrus: noise on a plane, drawn out along the wind
rng = np.random.default_rng(7); N = 1024; base = rng.standard_normal((N, N)).astype(np.float32)
def octave(u, v): return map_coordinates(base, [v % N, u % N], order=3, mode='grid-wrap')
def fbm(u, v, n=5): return sum(octave(u * 2 ** k + 91 * k, v * 2 ** k + 37 * k) * .55 ** k for k in range(n))
az = (np.arange(W) + .5) / W * 2 * np.pi; e = np.radians(np.maximum(el, 1.5)); r = np.cos(e) / np.sin(e); px = (r[:, None] * np.cos(az)[None]).astype(np.float32); pz = (r[:, None] * np.sin(az)[None]).astype(np.float32)
def at(turn, seed):
    c, d = np.cos(turn), np.sin(turn); u = px * c + pz * d; v = -px * d + pz * c; bend = fbm(u * .35 + seed, v * .35, 2) * .16
    fibre = fbm(u * 1.1 + seed, (v + bend) * 9, 7); veil = fbm(u * .7 + 200 + seed, (v + bend) * 1.5 + 13, 5)
    return ss(-1.1, 2.7, veil) * (.45 + .55 * ss(-1.3, 1.9, fibre))   # the shader takes the thick end of it for a fair noon, much more for an evening
cir = np.maximum(at(.55, 0), .8 * at(.75, 310)) * ss(1.5, 7., el)[:, None] * ss(89., 55., el)[:, None]
out = np.stack([cover, light, np.clip(cir, 0, 1)], -1); Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save('public/render/sky_clouds.jpg', quality=90, subsampling=0)
prev = np.concatenate([np.repeat(out[..., k:k + 1], 3, -1) for k in range(3)], 0); Image.fromarray((prev * 255).astype(np.uint8)).resize((1600, 1200)).save('shots/ref/clouds.jpg')

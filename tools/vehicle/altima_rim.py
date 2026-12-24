"""The Altima's rim texture is a photograph: the light of that day is in it (dark above, bright below), and it turned with the wheel.
Every point becomes the mean of its ten equals (five spokes and their mirror images), so what is left is what the wheel itself has.
Writes tools/vehicle/tex/Altima_t2.png, which the bake takes instead of t2.jpg.   python -X utf8 tools/vehicle/altima_rim.py"""
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd, optimize as op
S = 'public/cars/Altima/tex/t2.jpg'; A = np.asarray(Image.open(S).convert('RGB')).astype(float) / 255; L = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4); h, w = A.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(float); G = L.mean(-1); k = w / 520
def turn(img, cx, cy, a, m, e=1., o=1):
    dx, dy = xx - cx, (yy - cy) * e; dx = dx * (-1 if m else 1); c, s = np.cos(a), np.sin(a); return nd.map_coordinates(img, [cy + (s * dx + c * dy) / e, cx + c * dx - s * dy], order=o, mode='nearest')
edge = nd.gaussian_gradient_magnitude(G ** .45, 1.2); 
def cost(p):
    r = np.hypot(xx - p[0], (yy - p[1]) * p[2]); m = (r > 60 * k) & (r < 180 * k); return -sum(np.corrcoef(edge[m], turn(edge, p[0], p[1], 2 * np.pi * i / 5, False, p[2])[m])[0, 1] for i in (1, 2, 3, 4))
b = op.minimize(cost, [257 * k, 264 * k, 1.], method='Nelder-Mead', options=dict(xatol=.02, fatol=1e-5, initial_simplex=[[257 * k, 264 * k, 1.], [260 * k, 264 * k, 1.], [257 * k, 267 * k, 1.], [257 * k, 264 * k, 1.02]])); cx, cy, e = b.x; print('centre', b.x.round(3), 'match', -b.fun / 4)
up = min(np.linspace(-.3, .3, 61), key=lambda a: -np.corrcoef(edge[(np.hypot(xx - cx, yy - cy) > 60 * k) & (np.hypot(xx - cx, yy - cy) < 180 * k)], turn(turn(edge, cx, cy, 0, True, e), cx, cy, a, False, e)[(np.hypot(xx - cx, yy - cy) > 60 * k) & (np.hypot(xx - cx, yy - cy) < 180 * k)])[0, 1]); print('mirror turn', up)
r = np.hypot(xx - cx, (yy - cy) * e); keep = (np.hypot(xx - 331 * k, yy - 167 * k) < 40 * k) | ((np.abs(xx - 187 * k) < 36 * k) & (np.abs(yy - 167 * k) < 34 * k)); W = (~nd.binary_dilation(keep, iterations=2)).astype(float)   # the brake disc and the bearing are pasted into two of the windows
s = np.zeros_like(L); t = np.zeros((h, w)); mir = lambda im: turn(turn(im, cx, cy, 0, True, e), cx, cy, up, False, e)
for i in range(5):
    a = 2 * np.pi * i / 5
    for q in (False, True):
        g = (lambda im: turn(mir(im), cx, cy, a, False, e)) if q else (lambda im: turn(im, cx, cy, a, False, e)); v = g(W); t += v; s += np.stack([g(L[..., c] * W) for c in range(3)], -1)
M = s / np.maximum(t, 1e-3)[..., None]; f = np.clip((r - 20 * k) / (4 * k), 0, 1) * np.clip((186 * k - r) / (3 * k), 0, 1); f = np.where(keep, 0, f)[..., None]; hub = L * (M[(r > 21 * k) & (r < 26 * k)].mean() / L[(r > 21 * k) & (r < 26 * k)].mean()); O = M * f + np.where((r < 40 * k)[..., None], hub, L) * (1 - f)
O = np.where(O <= .0031308, O * 12.92, 1.055 * np.clip(O, 1e-9, 1) ** (1 / 2.4) - .055); os.makedirs('tools/vehicle/tex', exist_ok=True); Image.fromarray((O.clip(0, 1) * 255 + .5).astype(np.uint8)).save('tools/vehicle/tex/Altima_t2.png'); o = Image.new('RGB', (1040, 520)); [o.paste(Image.open(p).convert('RGB').resize((520, 520)), (x, 0)) for p, x in ((S, 0), ('tools/vehicle/tex/Altima_t2.png', 520))]; o.save('shots/lots/altrim.jpg', quality=90)

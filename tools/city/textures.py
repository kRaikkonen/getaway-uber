# Material tiles of the city from CC0 scans: high-passed (no visible repeat), mean brought to 0.35 linear, so that shaders set the real albedo.
# albedo_{512,1024}.jpg and surface_{...}.jpg (normal xy, roughness): 4 x 4 grids, layer = row * 4 + column. Also street.png and signs.png.
import numpy as np, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
ROOT = 'D:/rally/Getaway/'; OUT = os.environ.get('TEX_OUT', ROOT + 'public/city/tex/'); CC = 'D:/rally/assets/cc0/polyhaven/'; os.makedirs(OUT, exist_ok=True)
N = 1024
def load(p, n=N): return np.asarray(Image.open(p).convert('RGB').resize((n, n), Image.LANCZOS), np.float32) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
def ph(n): d = f'{CC}{n}/{n}'; a = load(d + '_diff_2k.jpg'); m = load(d + '_arm_2k.jpg'); return a, load(d + '_nor_gl_2k.jpg'), m[..., 1], m[..., 0]
def own(n, folder='tex'): d = f'{ROOT}public/{folder}/{n}'; m = load(d + '_mask.jpg'); return load(d + '_albedo.jpg'), load(d + '_normal.jpg'), 1 - m[..., 1], m[..., 0]
def heal(m):
    """asphalt_02 without its long cracks: the dark lines are filled from a clean part of the same scan."""
    a, n, r, ao = m; g = a.mean(-1); dark = ndi.gaussian_filter(g, 2, mode='wrap') < ndi.gaussian_filter(g, 60, mode='wrap') * .8; w = ndi.gaussian_filter(ndi.binary_dilation(dark, iterations=9).astype(np.float32), 5, mode='wrap').clip(0, 1); k = (0, int(N * .37))
    f = lambda t: t * (1 - (w if t.ndim == 2 else w[..., None])) + np.roll(t, k, (0, 1)) * (w if t.ndim == 2 else w[..., None]); return f(a), f(n), f(r), f(ao)
def crop(m, top): return tuple(np.asarray(Image.fromarray((t[int(top * N):] * 255).clip(0, 255).astype(np.uint8)).resize((N, N), Image.LANCZOS), np.float32) / 255 for t in m)
L = [  # source, strength of what stays of the low frequencies, contrast
  (heal(ph('asphalt_02')), .25, .8), (ph('asphalt_04'), .3, .9), (ph('concrete_wall_008'), .15, .6), (own('terrain_grass_green'), .4, 1.),
  (own('terrain_grass_dry'), .4, 1.), (own('terrain_gravel'), .4, 1.), (own('terrain_dirt'), .4, 1.), (ph('red_bricks_04'), .06, .7),
  (ph('painted_plaster_wall'), .15, .8), (ph('rustic_stone_wall_02'), .4, 1.), (own('wall_clapboard', 'props/tex'), .25, .55), (own('metal_corrugated', 'props/tex'), .4, .8),
  (own('roof_flat', 'props/tex'), .4, 1.), (crop(ph('roof_slates_03'), .066), .3, 1.), (ph('weathered_plank_siding'), .4, 1.), (own('terrain_forest_litter'), .5, 1.)]
def mats():
    # the scan's bricks are red between pale joints: evened out channel by channel its bricks would still tint every wall red, so of the bricks only light and dark stay (7)
    A, S = [], []
    for i, ((a, n, r, ao), keep, con) in enumerate(L):
        a = lin(a) * (.5 + .5 * ao[..., None]); low = np.stack([ndi.gaussian_filter(a[..., c], N / 7, mode='wrap') for c in range(3)], -1); mean = a.mean((0, 1))
        a = a / (low * (1 - keep) + mean * keep) * (1 - keep) + a / mean * keep; g = a.mean(-1, keepdims=True); a = g + (a - g) * (.12 if i == 7 else .9); a = 1 + (a / a.mean((0, 1)) - 1) * con
        A.append(srgb(np.clip(a * .35, 0, 1))); S.append(np.dstack([n[..., 0], n[..., 1], np.clip(r, 0, 1)])); print(len(A) - 1, mean.round(3), 'rough', r.mean().round(2))
    for name, T, q in (('albedo', A, 88), ('surface', S, 90)):
        g = np.vstack([np.hstack(T[k * 4:k * 4 + 4]) for k in range(4)]); im = Image.fromarray((g.clip(0, 1) * 255 + .5).astype(np.uint8))
        if name == 'albedo': im.save(f'{OUT}{name}_1024.jpg', quality=q)
        if name == 'albedo': im = Image.fromarray((np.vstack([np.hstack([srgb(lin(t).reshape(512, 2, 512, 2, 3).mean((1, 3))) for t in T[k * 4:k * 4 + 4]]) for k in range(4)]) * 255 + .5).astype(np.uint8))
        else: im = Image.fromarray((np.vstack([np.hstack([t.reshape(512, 2, 512, 2, 3).mean((1, 3)) for t in T[k * 4:k * 4 + 4]]) for k in range(4)]) * 255 + .5).astype(np.uint8))
        im.save(f'{OUT}{name}_512.jpg', quality=q, subsampling=0 if name == 'surface' else 2)
def noise(n, f, rng, oct=5, p=.5):
    out = np.zeros((n, n)); a = 1.
    for o in range(oct):
        k = f * 2 ** o
        if k > n // 2: break
        out += a * ndi.zoom(np.pad(rng.standard_normal((k, k)), 2, mode='wrap'), n / k, order=3, mode='grid-wrap', grid_mode=True)[int(2 * n / k):int(2 * n / k) + n, int(2 * n / k):int(2 * n / k) + n]; a *= p
    return (out - out.mean()) / out.std()
def street():
    """16 m of worn street, repeating: R sealed cracks (tar snakes), G open cracks, B blotches (stains, puddles)."""
    rng = np.random.default_rng(4); n = 1024; s = 2; W = n * s; tar, crk = Image.new('L', (W * 3, W * 3)), Image.new('L', (W * 3, W * 3)); dt, dc = ImageDraw.Draw(tar), ImageDraw.Draw(crk); px = W / 16
    def line(d, x, y, a, L, w, wob, col):
        pts = []; 
        for _ in range(int(L * 5)): pts.append((x, y)); a += rng.normal() * wob; x += math.cos(a) * px / 5; y += math.sin(a) * px / 5
        for ox in (0, W, 2 * W):
            for oy in (0, W, 2 * W): d.line([(u + ox, v + oy) for u, v in pts], fill=col, width=int(w), joint='curve')
        return pts
    for _ in range(9): line(dt, rng.uniform(0, W), rng.uniform(0, W), rng.choice([0, math.pi / 2, math.pi]) + rng.normal() * .18, rng.uniform(4, 11), rng.uniform(.035, .065) * px, .2, int(rng.uniform(170, 255)))
    for _ in range(26):
        p = line(dc, rng.uniform(0, W), rng.uniform(0, W), rng.uniform(0, 6.28), rng.uniform(1, 5), 2.2, .3, 255)
        for _ in range(3): q = p[rng.integers(len(p))]; line(dc, q[0], q[1], rng.uniform(0, 6.28), rng.uniform(.4, 1.6), 1.6, .4, 210)
    # a field of alligator cracks: borders of a Voronoi diagram, only in places
    P = rng.uniform(0, 16, (900, 2)); P9 = np.concatenate([P + (i * 16, j * 16) for i in (-1, 0, 1) for j in (-1, 0, 1)]); from scipy.spatial import cKDTree
    g = np.stack(np.meshgrid((np.arange(n) + .5) / 64, (np.arange(n) + .5) / 64), -1).reshape(-1, 2); d = cKDTree(P9).query(g, 2)[0]; vor = np.clip(1 - (d[:, 1] - d[:, 0]) / .035, 0, 1).reshape(n, n); where = np.clip(noise(n, 3, rng, 3) * 1.2 - 1.3, 0, 1)
    c = lambda im: np.asarray(im.crop((W, W, 2 * W, 2 * W)).resize((n, n), Image.LANCZOS), np.float32) / 255
    b = noise(n, 4, rng, 7, .55); Image.fromarray((np.dstack([c(tar), np.maximum(c(crk), vor * where), np.clip(.5 + b * .19, 0, 1)]) * 255).astype(np.uint8)).save(OUT + 'street.png', optimize=True)
def signs():
    """1024 x 1024: 12 rows of 4 shop signs (256 x 64), 2 rows of 8 street names... rows of 4 (256 x 64), 2 posters (512 x 256) at the bottom."""
    rng = np.random.default_rng(8); im = Image.new('RGB', (1024, 1280), (20, 20, 22)); d = ImageDraw.Draw(im); F = 'C:/Windows/Fonts/'
    fonts = [f for f in ('impact.ttf', 'georgiab.ttf', 'arialbd.ttf', 'BOD_B.TTF', 'segoeuib.ttf', 'trebucbd.ttf', 'ROCKB.TTF', 'GILB____.TTF', 'framd.ttf', 'verdanab.ttf', 'constanb.ttf', 'seguibl.ttf', 'BRUSHSCI.TTF', 'courbd.ttf') if os.path.exists(F + f)]
    names = ['WASATCH COFFEE', 'Rio Verde Diner', 'BEEHIVE PAWN', 'Granite Books', 'LUCKY 7 LIQUOR', 'Alpine Dental', 'NOODLE HOUSE', 'Sugar & Salt', 'TRAX STOP CAFE', 'Bonanza Loans', 'COPPERTOP BAR', 'Seagull Tacos', 'DESERT RECORDS', 'Moab Outfitters', 'KING BARBER', 'Red Rock Pizza',
             'CITY LAUNDRY', 'Juniper Florist', 'EAST BENCH GYM', 'Quick Copy', 'OASIS SUSHI', 'Salt Flats Garage', 'CRYSTAL NAILS', 'Pioneer Hardware', 'NEON ARCADE', 'Little Saigon', 'STATE ST. MUSIC', 'Snowbird Optics', 'VAPE & SMOKE', 'Bluebird Bakery', 'CAPITOL CLEANERS', 'Antelope Bikes',
             'FOOTHILL BANK', 'Thai Orchid', 'BIG SKY MATTRESS', 'Olive & Fig', 'NIGHT OWL DELI', 'Tenth East Vet', 'PHO 400', 'Marmalade Cafe', 'UTAH LAW GROUP', 'Mesa Tattoo', 'GOLDEN SPIKE BBQ', 'CITY IMPOUND LOT', 'PARK & PAY', 'SPARKLE CAR WASH', 'WASATCH FUEL', 'PIONEER PAINT CO.']
    pal = [((150, 24, 20), (250, 240, 220)), ((18, 60, 44), (240, 226, 180)), ((22, 34, 70), (255, 214, 90)), ((235, 230, 215), (150, 30, 26)), ((24, 24, 26), (255, 255, 255)), ((230, 176, 40), (30, 24, 16)), ((240, 240, 236), (20, 60, 110)), ((40, 90, 100), (250, 250, 245)), ((90, 40, 26), (245, 220, 170)), ((24, 24, 26), (255, 90, 60)), ((26, 26, 30), (110, 230, 220))]
    def text(x, y, w, h, s, f, col, pad=.12):
        z = int(h * .78)
        while z > 8:
            ft = ImageFont.truetype(F + f, z); b = d.textbbox((0, 0), s, font=ft)
            if b[2] - b[0] < w * (1 - pad) and b[3] - b[1] < h * .74: break
            z -= 1
        d.text((x + (w - b[2] - b[0]) / 2, y + (h - b[3] - b[1]) / 2), s, font=ft, fill=col)
    for i, s in enumerate(names):
        x, y = i % 4 * 256, i // 4 * 64; bg, fg = pal[rng.integers(len(pal))]; rim = rng.random() < .5; ft_ = fonts[rng.integers(len(fonts))]
        if i not in (21, 43, 44, 45, 47): continue                                    # only the game's own places; every other name in the city is a real one (names.py)
        d.rectangle((x, y, x + 255, y + 63), fill=bg)
        if rim: d.rectangle((x + 4, y + 4, x + 251, y + 59), outline=fg, width=2)
        text(x, y, 256, 64, s, ft_, fg)
    # the tenants' sign of the car park behind The Other Place (docs/observed_named.md): 192 x 256 at the lower left
    d.rectangle((0, 1024, 191, 1279), fill=(238, 238, 232)); d.rectangle((9, 1080, 182, 1246), fill=(111, 143, 136)); [text(4, 1029 + 24 * k, 184, 25, s, 'arialbd.ttf', (150, 156, 158), .3) for k, s in enumerate(('NOTICE', 'PARKING FOR'))]
    for k, s in enumerate(('THE OTHER PLACE', 'COSMO PROF', 'COMPUTER REPAIR', 'SWEET CAKES BAKERY SHOP')): text(9, 1085 + 40 * k, 174, 38 if k < 3 else 40, s, 'ARIALNB.TTF', (246, 246, 240), .1)
    [d.rectangle((26 + 5 * k, 1253 + 11 * k, 166 - 9 * k, 1256 + 11 * k), fill=(160, 164, 164)) for k in range(2)]
    a = np.asarray(im); a = np.clip(a.astype(np.float32) + noise(1024, 32, rng, 5)[..., None][np.arange(1280) % 1024] * 3, 0, 255).astype(np.uint8); Image.fromarray(a).save(OUT + 'signs.png', optimize=True)
if __name__ == '__main__':
    w = sys.argv[1:] or ['mats', 'street', 'signs']; [globals()[f]() for f in w]

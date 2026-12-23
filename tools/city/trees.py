# Street trees in leaf (the library's city trees are bare): two broadleaf shapes and a spruce, two levels of detail each, from
# the library's twig scans; and their pictures for the distance, drawn from the same geometry.
# trees.bin: per tree and level position f32x3, normal i8x4, uv f32x2, extra u8x4 (sway, occlusion, leaf 1 / wood 0, random), index u16.
# leaf.png: twigs, R brightness, G wood, B cover. treecards.png: R brightness x occlusion, G wood, B cover, 2 x 2 (round, tall, spruce, round b).
import numpy as np, json, math, gzip
from PIL import Image
from scipy import ndimage as ndi
ROOT = 'D:/rally/Getaway/'; OUT = ROOT + 'public/city/'; TEX = ROOT + 'public/veg/tex/'

def twigs():
    out = []
    for n in ('T_Twig_broadleaf_Albedo', 'T_Twig_conifer_Albedo'):
        a = np.asarray(Image.open(TEX + n + '.webp').convert('RGBA').resize((512, 512), Image.LANCZOS), np.float32) / 255; c, al = a[..., :3], a[..., 3]
        lum = c.mean(-1); wood = np.clip((c[..., 0] - c[..., 1]) * 6, 0, 1) if 'broad' in n else np.clip((c[..., 0] - c[..., 1]) * 8 - .1, 0, 1)
        m = al > .5; lum = lum / lum[m].mean() * .5
        i = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); lum, wood = lum[tuple(i)], wood[tuple(i)]     # colour runs on past the edge
        out.append(np.dstack([np.clip(lum, 0, 1), wood, al]))
    # a loose spray of many small twigs: daylight between them and a ragged edge (a closed clump reads as one huge leaf), the lower ones in the shade of the upper
    g = np.random.default_rng(12); src = [Image.fromarray((out[0][j * 256:j * 256 + 256, i * 256:i * 256 + 256] * 255).astype(np.uint8)) for i in (0, 1) for j in (0, 1)]; acc = np.dstack([np.full((512, 512), .5), np.zeros((512, 512)), np.zeros((512, 512))]).astype(np.float32); N = 150
    for k in range(N):
        r = g.random() ** .55 * 226; w = g.uniform(0, 6.283); x, y = 256 + math.cos(w) * r, 256 + math.sin(w) * r; s = int(g.uniform(46, 74)); t = src[g.integers(4)].resize((s, s), Image.LANCZOS).rotate(g.uniform(0, 360), Image.BICUBIC, expand=True)
        q = np.asarray(t, np.float32) / 255; h, v = q.shape[:2]; x0, y0 = int(x - v / 2), int(y - h / 2)
        if x0 < 4 or y0 < 4 or x0 + v > 508 or y0 + h > 508 or math.sin(w * 5 + 1.3) * 34 + math.sin(w * 3) * 26 + 188 < r: continue
        a = np.clip((q[..., 2] - .35) * 4, 0, 1)[..., None]; d = acc[y0:y0 + h, x0:x0 + v]
        sh = ndi.gaussian_filter(a[..., 0], 3.5); under = acc[y0 + 4:y0 + 4 + h, x0 + 2:x0 + 2 + v] if y0 + 4 + h < 512 and x0 + 2 + v < 512 else d; under[..., 0] *= 1 - .42 * sh            # its shadow on what lies below
        c = np.dstack([q[..., 0] * (.62 + .55 * k / N + g.normal(0, .13)), q[..., 1] * .6, np.ones((h, v))]); d[:] = d * (1 - a) + c * a
    m = acc[..., 2] > .5; print('spray covers', round(float(m.mean()), 2)); i = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True); acc[..., 0] = acc[..., 0][tuple(i)]; acc[..., 1] = acc[..., 1][tuple(i)]; out[0] = acc.clip(0, 1)
    return np.vstack(out)                                               # 512 wide, 1024 high

class T:
    def __init__(s): s.p, s.n, s.uv, s.e, s.i = [], [], [], [], []; s.k = 0
    def add(s, p, n, uv, e, i): s.p += [*p]; s.n += [*n]; s.uv += [*uv]; s.e += [*e]; s.i += [s.k + j for j in i]; s.k += len(p)

def norm(v): return v / (np.linalg.norm(v) + 1e-9)
def tube(t, pts, rad, sides, sway):
    V, N, U, E, I = [], [], [], [], []; L = 0
    for k, (p, r) in enumerate(zip(pts, rad)):
        d = norm(pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]); a = norm(np.cross(d, [0.31, 0.2, 1.])); b = np.cross(d, a)
        if k: L += np.linalg.norm(p - pts[k - 1])
        for s in range(sides + 1):
            w = s / sides * 2 * math.pi; q = a * math.cos(w) + b * math.sin(w); V.append(p + q * r); N.append(q); U.append((s / sides, L)); E.append((sway[k], .75, 0, 0))
        if k:
            for s in range(sides): o = (k - 1) * (sides + 1) + s; m = sides + 1; I += [o, o + m, o + 1, o + 1, o + m, o + m + 1]
    t.add(V, N, U, E, I)

def leafcard(t, c, face, up, size, tile, crown, ry, sway, occ, r, row, whole=False):
    a = norm(np.cross(up, face)); b = norm(np.cross(face, a)); x0, y0 = tile % 2 * .5, tile // 2 * .25 + row * .5; h = size
    dx, dy = .5, .25
    if whole: x0, y0, dx, dy = 0, row * .5, 1., .5                            # all four twigs: leaves of half the size
    V = [c - a * h * .5 - b * h * .12, c + a * h * .5 - b * h * .12, c + a * h * .5 + b * h * .88, c - a * h * .5 + b * h * .88]
    N = [norm(norm((v - crown) / ry) + np.array([0, .25, 0]) + face * .45) for v in V]
    t.add(V, N, [(x0 + .004, y0 + dy - .004), (x0 + dx - .004, y0 + dy - .004), (x0 + dx - .004, y0 + .004), (x0 + .004, y0 + .004)], [(sway, occ, 1, r)] * 4, [0, 1, 2, 0, 2, 3])

def broad(seed, H, R, base, lod):
    """A trunk that forks into limbs, leaf clusters round their ends: many small on a lumpy crown."""
    g = np.random.default_rng(seed); t = T(); crown = np.array([0, base + (H - base) * .5, 0]); ry = np.array([R, (H - base) * .52, R]); sides = 7 if lod == 0 else 4
    bend = g.normal(0, .12, 2); trunk = [np.array([bend[0] * k * k, k * H * .55, bend[1] * k * k]) for k in np.linspace(0, 1, 5 if lod == 0 else 3)]; r0 = .017 * H
    tube(t, trunk, np.linspace(1.25, .5, len(trunk)) * r0, sides, np.linspace(0, .35, len(trunk))); limbs = []
    lumps = [(norm(g.normal(0, 1, 3) * [1, .8, 1]) * g.uniform(.46, .76), g.uniform(.34, .52)) for _ in range(11)]
    for k in range(9):
        f = .42 + .55 * k / 9; a = k * 2.4 + g.normal(0, .3); p0 = np.array([np.interp(f, np.linspace(0, 1, len(trunk)), [q[j] for q in trunk]) for j in range(3)]); L = lumps[k][0] * ry * .85 + crown
        mid = (p0 + L) / 2 + np.array([0, -.25, 0]) + g.normal(0, .15, 3); tube(t, [p0, mid, L], np.array([.42, .26, .1]) * r0 * (1.1 - f * .4), 5 if lod == 0 else 3, [f * .35, .5, .75]); limbs.append(L)
        if lod == 0:
            for _ in range(2): e = mid + (L - mid) * g.uniform(.1, .6) + g.normal(0, 1, 3) * ry * .28; tube(t, [mid, e], np.array([.16, .05]) * r0, 3, [.5, .8])
    n = 860 if lod == 0 else 270; size = R * (.30 if lod == 0 else .50); made = 0
    while made < n:
        l = lumps[g.integers(len(lumps))]; d = norm(g.normal(0, 1, 3)); q = l[0] + d * l[1] * g.uniform(.55, 1.) ** .5; rad = np.linalg.norm(q)
        if rad > 1.08 or q[1] < -.92: continue
        c = crown + q * ry; face = norm(d + norm(q) * .5 + g.normal(0, .7, 3)); up = norm(np.array([0, 1, 0]) + g.normal(0, .5, 3) + d * .4); occ = np.clip(.30 + .62 * rad ** 1.6 + .16 * q[1], .15, 1)
        leafcard(t, c, face, up, size * g.uniform(.75, 1.2), g.integers(4), crown, ry, .55 + .45 * min(rad, 1), occ, g.random(), 0, True); made += 1
    return t

def spruce(seed, H, R, lod):
    g = np.random.default_rng(seed); t = T(); crown = np.array([0, H * .3, 0]); ry = np.array([R, H * .7, R]); tube(t, [np.zeros(3), np.array([0, H * .9, 0])], [.016 * H, .002 * H], 6 if lod == 0 else 3, [0, .5])
    n = 380 if lod == 0 else 130
    for k in range(n):
        f = 1 - math.sqrt(1 - (k + .5) / n * .985); y = H * (.06 + .86 * f); r = R * (1 - f) ** .85 * g.uniform(.62, 1.); a = k * 2.39996; d = np.array([math.cos(a), 0, math.sin(a)]); size = (R * (.52 if lod == 0 else .86)) * (1 - f * .45)
        c = np.array([0, y, 0]) + d * max(r - size * .55, 0); up = norm(d + np.array([0, -.28 + .5 * f, 0]) + g.normal(0, .12, 3)); face = norm(np.array([0, 1, 0]) * .8 + d * .45 + g.normal(0, .3, 3))
        leafcard(t, c, face, up, size, g.integers(4), crown, ry, .3 + .5 * f, np.clip(.35 + .6 * r / (R * (1 - f) ** .85 + .01) + g.uniform(-.1, .1), .2, 1), g.random(), 1)
    return t

def picture(t, atlas, H, W, N=512):
    """An orthographic view from the side, with depth: what the card shows."""
    P, UV, E, I = np.array(t.p), np.array(t.uv), np.array(t.e, float), np.array(t.i).reshape(-1, 3); S = 2; n = N * S; img = np.zeros((n, n, 3), np.float32); z = np.full((n, n), -1e9)
    sx = (P[:, 0] / W * .5 + .5) * n; sy = (1 - P[:, 1] / H) * n
    for a, b, c in I:
        x0, x1 = int(max(0, min(sx[a], sx[b], sx[c]))), int(min(n - 1, max(sx[a], sx[b], sx[c]))) + 1; y0, y1 = int(max(0, min(sy[a], sy[b], sy[c]))), int(min(n - 1, max(sy[a], sy[b], sy[c]))) + 1
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); den = (sy[b] - sy[c]) * (sx[a] - sx[c]) + (sx[c] - sx[b]) * (sy[a] - sy[c])
        if abs(den) < 1e-6: continue
        u = ((sy[b] - sy[c]) * (X - sx[c]) + (sx[c] - sx[b]) * (Y - sy[c])) / den; v = ((sy[c] - sy[a]) * (X - sx[c]) + (sx[a] - sx[c]) * (Y - sy[c])) / den; w = 1 - u - v; m = (u >= 0) & (v >= 0) & (w >= 0)
        if not m.any(): continue
        d = u * P[a, 2] + v * P[b, 2] + w * P[c, 2]; occ = E[a, 1]
        if E[a, 2] > .5:
            U = u * UV[a, 0] + v * UV[b, 0] + w * UV[c, 0]; V = u * UV[a, 1] + v * UV[b, 1] + w * UV[c, 1]; q = atlas[(V * 1023).astype(int).clip(0, 1023), (U * 511).astype(int).clip(0, 511)]; m &= q[..., 2] > .45; col = np.dstack([q[..., 0] * occ, q[..., 1], np.ones_like(d)])
        else: col = np.dstack([np.full_like(d, .5), np.ones_like(d), np.ones_like(d)])
        s = z[y0:y1, x0:x1]; m &= d > s; s[m] = d[m]; img[y0:y1, x0:x1][m] = col[m]
    out = img.reshape(N, S, N, S, 3).mean((1, 3)); cov = np.maximum(out[..., 2:3], 1e-3); full = out[..., 2] > .02; c = np.where(full[..., None], out / cov, 0); i = ndi.distance_transform_edt(~full, return_distances=False, return_indices=True); c = c[tuple(i)]
    return np.dstack([c[..., 0], c[..., 1], out[..., 2]])

def run():
    atlas = twigs(); Image.fromarray((atlas * 255).astype(np.uint8)).save(OUT + 'tex/leaf.png', optimize=True)
    kinds = [('round', 9., 3.9, 2.5, lambda l: broad(3, 9., 3.9, 2.5, l)), ('tall', 12.5, 3.5, 2.7, lambda l: broad(8, 12.5, 3.5, 2.7, l)), ('spruce', 12., 2.7, 0, lambda l: spruce(5, 12., 2.7, l)), ('round2', 8.4, 4.1, 2.2, lambda l: broad(21, 8.4, 4.1, 2.2, l))]
    blob = b''; J = []; cards = []
    for name, H, R, _, f in kinds:
        W = R * 1.25; top = H * 1.06; ls = []
        for lod in (0, 1):
            if name == 'round2': break
            t = f(lod); n = t.k; a = [np.array(t.p, '<f4').tobytes(), np.column_stack([np.round(np.array(t.n) * 127), np.zeros(n)]).astype(np.int8).tobytes(), np.array(t.uv, '<f4').tobytes(), np.round(np.array(t.e, float) * 255).astype(np.uint8).tobytes(), np.array(t.i, '<u2').tobytes()]
            blob += b'\0' * (-len(blob) % 4); ls.append(dict(at=len(blob), n=n, i=len(t.i))); blob += b''.join(a); print(name, lod, n, len(t.i) // 3)
        cards.append(picture(f(0), atlas, top, W)); J.append(dict(name=name, h=top, w=W, lods=ls))
    open(OUT + 'trees.bin', 'wb').write(gzip.compress(blob, 9, mtime=0)); json.dump(J, open(OUT + 'trees.json', 'w'))
    g = np.vstack([np.hstack(cards[:2]), np.hstack(cards[2:])]); Image.fromarray((g.clip(0, 1) * 255).astype(np.uint8)).save(OUT + 'tex/treecards.png', optimize=True)
if __name__ == '__main__': run()

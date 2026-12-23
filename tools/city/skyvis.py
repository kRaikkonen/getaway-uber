# skyvis.png: cosine-weighted share of sky at 1, 7, 18, 45 m above the ground (torch, CUDA). python skyvis.py <cache> <out>
import sys, math, time, numpy as np, torch, torch.nn.functional as TF
from PIL import Image
t0 = time.time(); D = 'cuda' if torch.cuda.is_available() else 'cpu'
roof = torch.from_numpy(np.load(sys.argv[1] + 'roof.npy')).to(D); g = torch.from_numpy(np.load(sys.argv[1] + 'ground.npy')).to(D); H1, W1 = roof.shape; H2, W2 = g.shape
r = roof[None, None]; zz, xx = torch.meshgrid(torch.arange(H2, device=D) * 2 + 1., torch.arange(W2, device=D) * 2 + 1., indexing='ij'); lev = torch.tensor([1., 7., 18., 45.], device=D)[:, None, None]; eye = g[None] + lev
N = 48; acc = torch.zeros_like(eye); dist = [1.5]
while dist[-1] < 250: dist.append(dist[-1] * 1.13 + .8)
for k in range(N):
    a = 2 * math.pi * (k + .5) / N; dx, dz = math.cos(a), math.sin(a); best = torch.zeros_like(eye)
    for s in dist:
        G = torch.stack([(xx + dx * s) / W1 * 2 - 1, (zz + dz * s) / H1 * 2 - 1], -1)[None]; h = TF.grid_sample(r, G, mode='bilinear', padding_mode='border', align_corners=False)[0, 0]
        best = torch.maximum(best, (h[None] - eye) / s)
    acc += 1 / (1 + best * best)                                   # cos^2 of the horizon
v = acc / N; own = TF.grid_sample(r, torch.stack([xx / W1 * 2 - 1, zz / H1 * 2 - 1], -1)[None], mode='bilinear', align_corners=False)[0, 0]
ok = (own[None] < eye - .5).float() if True else None; ok[0] = (own < g + .6).float()
def blur(a, k):
    c = torch.exp(-torch.linspace(-2, 2, 2 * k + 1, device=D) ** 2); c = c / c.sum(); a = TF.conv2d(TF.pad(a, (k, k, 0, 0), mode='replicate'), c.view(1, 1, 1, -1).expand(4, 1, 1, -1), groups=4); return TF.conv2d(TF.pad(a, (0, 0, k, k), mode='replicate'), c.view(1, 1, -1, 1).expand(4, 1, -1, 1), groups=4)
V, O = (v * ok)[None], ok[None]; out = v[None] * O
for k in (1, 3, 8, 24): 
    w = blur(O, k); f = blur(V, k) / w.clamp_min(1e-4); done = (out > 0) | (O > 0); out = torch.where(done, out, torch.where(w > .02, f, out))
out = torch.where(out > 0, out, v[None]); out = blur(out, 1)[0].clamp(0, 1)
Image.fromarray((out * 255 + .5).byte().permute(1, 2, 0).cpu().numpy(), 'RGBA').save(sys.argv[2] + 'skyvis.png', optimize=True); print('skyvis', round(time.time() - t0, 1), 's', out.mean((1, 2)).tolist())

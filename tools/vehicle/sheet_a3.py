# sheet_a3.py uv.raw texture out : looks the texture up at the uv of every pixel; grows the edges over the gaps
import sys, numpy as np; from PIL import Image; from scipy.ndimage import distance_transform_edt as edt
S = 512; uv = np.fromfile(sys.argv[1], np.float32).reshape(S, S, 2); t = np.array(Image.open(sys.argv[2]).convert('RGB').resize((1024, 1024), Image.BOX)); hit = uv[..., 0] >= 0
x = np.clip((uv[..., 0] % 1) * 1024, 0, 1023).astype(int); y = np.clip((1 - uv[..., 1] % 1) * 1024, 0, 1023).astype(int); c = t[y, x]
for a, b in ((0, S // 4), (S // 4, S // 2), (S // 2, S)):
    d, i = edt(~hit[a:b], return_indices=True); q = c[a:b][i[0], i[1]]; q[d > 40] = 235; c[a:b] = q
Image.fromarray(c).save(sys.argv[3], quality=86, method=6)

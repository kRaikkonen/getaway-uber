# atlas.py job.json : packs the textures a car uses into one webp and writes small raw RGBA copies for the bake's own sampling.
import sys, json, os; import numpy as np; from PIL import Image
job = json.load(open(sys.argv[1])); G = 6
for t in job['textures']:
    if t.get('max'):
        w, h = Image.open(t['file']).size; k = min(1, t['max'] / max(w, h)); t['w'], t['h'] = max(8, round(w * k)), max(8, round(h * k))
items = sorted(job['textures'], key=lambda t: -t['h'])
def fits(S):
    x = 40; y = row = 0
    for t in items:
        if t['w'] == 0: continue
        W, H = t['w'] + 2 * G, t['h'] + 2 * G
        if x + W > S: x = 0; y += max(row, 40); row = 0
        if W > S or y + H > S: return False
        x += W; row = max(row, H)
    return True
S = 512
while not fits(S): S *= 2
atlas = Image.new('RGBA', (S, S), (255, 255, 255, 255)); rects = {}; x = 40; y = 0; row = 0     # the corner stays white
for t in items:
    im = Image.open(t['file']); im = im.convert('RGBA'); a = np.array(im)
    if not t['alpha']: a[..., 3] = 255
    else:                                    # colour under the transparent texels: the nearest opaque one, so that the edges do not fringe
        from scipy.ndimage import distance_transform_edt as edt
        i = edt(a[..., 3] < 128, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][i[0], i[1]]
    im = Image.fromarray(a); small = im.resize((256, 256), Image.BOX); open(t['raw'], 'wb').write(np.array(small).tobytes())
    if t['w'] == 0: continue
    im = im.resize((t['w'], t['h']), Image.LANCZOS); W, H = t['w'] + 2 * G, t['h'] + 2 * G
    if x + W > S: x = 0; y += max(row, 40); row = 0
    p = np.pad(np.array(im), ((G, G), (G, G), (0, 0)), mode='edge'); atlas.paste(Image.fromarray(p), (x, y)); rects[t['key']] = [x + G, y + G, t['w'], t['h']]; x += W; row = max(row, H)
used = y + row; h = S
while h // 2 >= max(used, 64): h //= 2
atlas.crop((0, 0, S, h)).save(job['out'] + '.new', 'WEBP', quality=job.get('quality', 82), method=6, exact=False); os.replace(job['out'] + '.new', job['out'])
if job.get('paint'):
    im = Image.open(job['paint']['file']).convert('RGB'); im.resize((job['paint']['size'],) * 2, Image.LANCZOS).save(job['paint']['out'] + '.new', 'WEBP', quality=84, method=6); os.replace(job['paint']['out'] + '.new', job['paint']['out'])
json.dump({'rects': rects, 'w': S, 'h': h, 'used': used}, open(job['result'], 'w'))

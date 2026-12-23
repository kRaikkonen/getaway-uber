# Photograph beside our picture from the same standpoint: python sheet.py [ids...] -> shots/lm_<id>.png   (specs: views.json)
#   views.json: { id: [ [photo or null, [crop x0 y0 x1 y1], [x, z, up, look x, look z, look up, fov], optional js], ... ] }
import sys, json, subprocess, os
from PIL import Image, ImageOps
R = 'D:/rally/Getaway/'; V = json.load(open(R + 'tools/landmarks/views.json')); ids = [a for a in sys.argv[1:] if not a.startswith('-')] or list(V); H = 900
run = {}
for i in ids:
    for k, (ph, crop, look, *js) in enumerate(V[i]):
        if ph: im = ImageOps.exif_transpose(Image.open(f'D:/rally/geodata/slc/photos/{ph}.jpg')).convert('RGB'); c = crop or [0, 0, 1, 1]; im = im.crop([int(c[0] * im.width), int(c[1] * im.height), int(c[2] * im.width), int(c[3] * im.height)]); im = im.resize((max(2, round(im.width * H / im.height)), H), 3)
        else: im = None
        w = im.width if im else round(H * (crop[0] if crop else 1.)); run.setdefault((w // 40 * 40, H), []).append((i, k, look, js[0] if js else '', im))
out = {}
for (w, h), L in run.items():
    a = ['node', 'tools/shot.mjs', 'http://127.0.0.1:5180/dev/landmarks.html', '--size', f'{w}x{h}', '--timeout', '150', '--do', 'trees(false)']; f = []
    for i, k, look, js, im in L: n = f'shots/_lm_{i}_{k}.png'; a += ['--do', ("setTier('day');" if 'setTier' not in js else '') + f"look({','.join(map(str, look))});{js};settle(14)", '--out', n]; f.append(n)
    r = subprocess.run(a, cwd=R, capture_output=True, text=True); e = [l for l in r.stdout.splitlines() if 'error' in l or 'exception' in l]; print(*e[:5], sep='\n') if e else None
    for (i, k, look, js, im), n in zip(L, f): out.setdefault(i, {})[k] = (im, n)
for i, d in out.items():
    pairs = []
    for k in sorted(d):
        im, n = d[k]; q = Image.open(R + n).convert('RGB'); c = [im, q] if im else [q]; os.remove(R + n); f = min(1, 1250 / max(a.width for a in c), 760 / H * (1 if c[0].width > 900 else 1.18)); pairs.append([a.resize((round(a.width * f), round(a.height * f)), 3) for a in c])
    rows = [[]]; W = 1960
    for c in pairs:
        w = sum(a.width + 4 for a in c)
        if w > W: c = [a.resize((round(a.width * W / w), round(a.height * W / w)), 3) for a in c]; w = W
        if rows[-1] and sum(a.width + 4 for a in rows[-1]) + w > W + 8: rows.append([])
        rows[-1] += c
    s = Image.new('RGB', (max(sum(a.width + 4 for a in r) for r in rows), sum(max(a.height for a in r) + 4 for r in rows))); y = 0
    for r in rows:
        x = 0
        for a in r: s.paste(a, (x, y)); x += a.width + 4
        y += max(a.height for a in r) + 4
    s.save(R + f'shots/lm_{i}.png'); print(i, s.size)

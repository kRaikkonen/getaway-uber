"""What a downloaded car is made of, before importing it: python tools/vehicle/imports/probe.py <id>   (list.json)
Sizes, up and long axis, tyres as found by name, every material with its triangles, colour, picture, alpha and where it lies."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); import numpy as np; from glb_parts import load
L = json.load(open(os.path.join(os.path.dirname(__file__), 'list.json'), encoding='utf-8')); f, length, _ = L[sys.argv[1]]
J, P, _ = load(os.path.expanduser(f'~/Downloads/cars/{f}.glb')); A = np.concatenate([p['pos'] for p in P]); lo, hi = np.percentile(A, [0.05, 99.95], 0)
print(sys.argv[1], f, 'parts', len(P), 'tris', sum(len(p['idx']) for p in P), 'box', (hi - lo).round(3), 'lo', lo.round(3), 'skins', len(J.get('skins', [])), 'scale', round(length / max(hi - lo), 5))
for i, m in enumerate(J.get('materials', [])):
    q = [p for p in P if p['mat'] == i]
    if not q: continue
    v = np.concatenate([p['pos'] for p in q]); b = m.get('pbrMetallicRoughness', {}); t = b.get('baseColorTexture', {}).get('index'); print(i, m.get('name'), 'tris', sum(len(p['idx']) for p in q), 'n', len(q), 'col', np.round(b.get('baseColorFactor', [1] * 4), 3).tolist(), 'tex' if t is not None else '-', m.get('alphaMode', '')[:3], 'lo', v.min(0).round(2).tolist(), 'hi', v.max(0).round(2).tolist())

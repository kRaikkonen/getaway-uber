"""Low things on campus that only the lidar knows (planter walls, terrace walls, plant rooms: osm, which has every campus building, draws none there)
get plain walls instead of a house's windows. finish_rows does it in every bake; run as a script it corrects the baked file in place.
/d/rally/geo/.venv python -X utf8 tools/city/blank_walls.py"""
import gzip, json, os, struct, sys
CAMPUS = (1480, -340, 2960, 470); LOW = 4.75

def unknown(b, H):
    c = b['g'].representative_point(); return b['id'][0] == 'lidar' and H < LOW and CAMPUS[0] < c.x < CAMPUS[2] and CAMPUS[1] < c.y < CAMPUS[3]

def blank(rows, B):
    n = 0
    for r in rows:
        if unknown(B[r['b']], r['H']): r['w'] = r['h'] = 0.; r['lit'] = 0.; r['gf'] = 0.; r['front'] = 0; n += 1
    return n

if __name__ == '__main__':
    import numpy as np, pickle
    os.chdir('D:/rally/Getaway'); sys.path.insert(0, 'tools/city'); st = pickle.load(open('tools/city/.cache_east/state.pkl', 'rb')); rows = st['rows']; F = 'public/city/buildings.bin.gz'
    raw = gzip.open(F).read(); k = struct.unpack('<I', raw[:4])[0]; h = json.loads(raw[4:4 + k]); size = h['rows'] * h['stride'] * 4; P = np.frombuffer(raw[-size:], '<f4').reshape(h['rows'], h['stride']).copy()
    same = max(abs(P[i, 18] - r['H']) + abs(P[i, 17] - r['seed']) for i, r in enumerate(rows)); assert same < 1e-3, ('the file is not from this bake', same)
    old = P.copy(); n = blank(rows, st['B'])
    for i, r in enumerate(rows): P[i, [2, 3, 11, 19, 29]] = r['w'], r['h'], r['lit'], r['gf'], r['front']
    print('blank', n, 'rows changed', int((P != old).any(1).sum())); out = raw[:-size] + P.astype('<f4').tobytes(); assert len(out) == len(raw)
    with open(F, 'wb') as f: f.write(gzip.compress(out, 9, mtime=0))

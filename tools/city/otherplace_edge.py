"""Round The Other Place (300 South / 500 East): what the user's own pictures (24 December) show on the ground, placed with the lidar and the aerial photo: gravel and lawn
between the kerb and the pavement of 500 East, the green electrical box, the shrubs along the restaurant's front. Goes into public/city/dressing.json
(street_facts/otherplace_edge.json, rerun after dressing.py).   /d/rally/geo/.venv python -X utf8 tools/city/otherplace_edge.py"""
import json, numpy as np
rows = [dict(kind='cover', p=[[-586.6, 78.6], [-580.95, 78.6], [-580.95, 92.6], [-583.2, 92.6], [-586.6, 90.6]], col='gravel', h=0),
        dict(kind='cover', p=[[-586.6, 101.2], [-580.95, 100.2], [-580.9, 112.6], [-586.6, 112.6]], col='lawn', h=0),
        dict(kind='cover', p=[[-629.4, 132.75], [-617.6, 132.75], [-617.6, 133.7], [-629.4, 133.7]], col='lawn', h=0),
        dict(kind='cabinet', p=[[-584.6, 89.6]], h=90, size=[1.5, 1.1, .85], col='#4f6b52')]
rng = np.random.default_rng(5); s = []
for x in [-628.6, -627.1, -625.9, -624.4, -623., -621.4, -620., -618.8, -614.8, -614., -612.6]: s += [round((x + rng.uniform(-.1, .1)) * 10), 1332, int(rng.integers(6, 9)), 0 if rng.random() < .7 else 2]
rows.append(dict(kind='greens', p=[[-629, 133]], s=s, note='otherplace_edge')); json.dump(rows, open('tools/city/street_facts/otherplace_edge.json', 'w'), separators=(',', ':'))
D = json.load(open('public/city/dressing.json', encoding='utf8')); n = len(D); D = [r for r in D if r.get('src') != 'otherplace_edge' and not (r['kind'] == 'bike_rack' and r['p'][0] == [-628, 137])]; D += [dict(r, src='otherplace_edge') for r in rows]
json.dump(D, open('public/city/dressing.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print(n, '->', len(D))

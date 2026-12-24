"""The north verge of 500 South opposite Trolley Square as the user's own photograph shows it (camera and places solved from it, shots/tmp/pnp2.py): a wide strip
of winter grass between kerb and pavement, the green transformer box, the yellow hydrant with the green bonnet, a sign seen from behind on a punched post, young trees.
Goes into public/city/dressing.json (rerun after dressing.py).   /d/rally/geo/.venv python -X utf8 tools/city/trolley_edge.py"""
import json, numpy as np
Z1 = 621.32; Z0 = 616.4; A, B = -300., -222.
rows = [dict(kind='cover', p=[[A, Z0], [B, Z0], [B, Z1], [A, Z1]], col='dry', h=0),
        dict(kind='cabinet', form='pad', p=[[-274.35, 617.95]], h=182, size=[1.25, .8, .68], col='#4c6a57'),
        dict(kind='hydrant', p=[[-268.9, 619.6]], h=200), dict(kind='cabinet', form='plate_post', p=[[-268.1, 619.95]], h=95, size=[.6, 0, 2.55])]
rng = np.random.default_rng(8); s = []
for x in np.arange(A + .3, B - .3, .42):
    for z in np.arange(Z0 + .25, Z1 - .2, .42):
        a, b = x + rng.uniform(-.2, .2), z + rng.uniform(-.2, .2)
        if abs(a + 274.35) < .85 and abs(b - 617.95) < .65: continue
        s += [round(a * 10), round(b * 10), int(rng.choice([1, 1, 2])), 2]
D = json.load(open('public/city/dressing.json', encoding='utf8')); n = len(D); D = [r for r in D if r.get('src') != 'trolley_edge'] + [dict(r, src='trolley_edge') for r in rows]
json.dump(D, open('public/city/dressing.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print(n, '->', len(D), len(s) // 4, 'tufts')
PLANTERS = ((-449.3, -434.2), (-467.3, -452.3))
# in front of Moda Newhouse on 500 South, after the user's photograph at dusk (camera solved from it): the lawn between pavement and kerb, and beside the pavement
# golden feather reed grass, dark red barberries and low green clumps
rows = [dict(kind='cover', p=[[-500., 649.25], [-432.5, 649.25], [-430.6, 650.2], [-432.5, 651.4], [-500., 651.4]], col='lawn', h=0), dict(kind='cover', p=[[-428.6, 654.6], [-420.2, 654.6], [-419.6, 658.4], [-428.6, 658.4]], col='soil', h=0)]
g, red = [], []
for x in np.arange(-428.2, -420.4, .62):
    for z in np.arange(655., 658.2, .62):
        a, b = x + rng.uniform(-.2, .2), z + rng.uniform(-.2, .2)
        if b > 656.9 and rng.random() < .55: red += [round(a * 10), round(b * 10), int(rng.choice([9, 11, 13])), 0]
        elif b < 655.5: g += [round(a * 10), round(b * 10), int(rng.choice([7, 8, 9])), 2]
        else: g += [round(a * 10), round(b * 10), int(rng.choice([9, 10, 11])), 4]
rows += [dict(kind='greens', p=[[-424., 656.]], s=g), dict(kind='greens', form='red', p=[[-424., 657.]], s=red)]
# cream roses in the two concrete planters of the forecourt (the landmark's own numbers)
ro, bu = [], []
for x0, x1 in PLANTERS:
    for x in np.arange(x0 + .5, x1 - .4, .5):
        for z in (656.1, 656.75): bu += [round((x + rng.uniform(-.1, .1)) * 10), round((z + rng.uniform(-.1, .1)) * 10), int(rng.choice([7, 8, 9])), 0]; ro += [round((x + rng.uniform(-.2, .2)) * 10), round((z + rng.uniform(-.25, .25)) * 10), int(rng.choice([11, 13, 15])), 1]
rows += [dict(kind='greens', p=[[-450., 656.]], s=bu, up=1.05), dict(kind='greens', p=[[-450., 656.5]], s=ro, up=1.05, flower='#d8c49a')]
D = [r for r in D if r.get('src') != 'moda_dusk'] + [dict(r, src='moda_dusk') for r in rows]
json.dump(D, open('public/city/dressing.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print(len(D), 'rows,', len(g) // 4, 'grasses', len(red) // 4, 'barberries')

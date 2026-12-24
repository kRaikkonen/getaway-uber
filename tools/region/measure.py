"""Lengths of the pieces the plan speaks of, from out/region_proto.json (one direction)."""
import json, math
j = json.load(open('D:/rally/Getaway/tools/region/out/region_proto.json', encoding='utf8'))
def sel(n, f=lambda x, z: True, both=1):
    t = 0
    for e in j['edges']:
        if n in (e['n'], e['ref']):
            p = e['p']
            for i in range(3, len(p), 3):
                if f(p[i], p[i + 2]): t += math.hypot(p[i] - p[i - 3], p[i + 2] - p[i - 1])
    return round(t / both)
print('I-15 600 South to I-80', sel('I-15', lambda x, z: 975 < z < 5000, 2), ' I-15 north of 600 South to z -6500', sel('I-15', lambda x, z: z < 975, 2), ' I-15 south of I-80', sel('I-15', lambda x, z: z > 5000, 2))
print('I-80 I-15 to Foothill', sel('I-80', lambda x, z: -2900 < x < 5400 and z > 4000, 2), ' Foothill to x 9231', sel('I-80', lambda x, z: x > 5400, 2), ' x 9231 to 13100 (OSM)', sel('I 80', lambda x, z: x < 13100, 2), ' I-80 west to x -5500', sel('I-80', lambda x, z: x < -3700 and z < 1000, 2))
print('Foothill OSM', sel('SR 186'), 'traced', sel('Foothill Drive', lambda x, z: z > 3347), ' Sunnyside east of Foothill', sel('Sunnyside Avenue', lambda x, z: x > 3315))
print('Emigration', sel('Emigration Canyon Road'), ' SR-65 south of the Emigration junction', sel('SR 65', lambda x, z: z > -1560), ' SR-201', sel('SR-201', both=2), ' I-215', sel('I-215', both=2))
print('SR 65 pieces', [(round(e['p'][0]), round(e['p'][2]), round(e['p'][-3]), round(e['p'][-1])) for e in j['edges'] if e['ref'] == 'SR 65'][:14])
print('Emigration ends', sorted({(round(e['p'][k]), round(e['p'][k + 2])) for e in j['edges'] if e['n'] == 'Emigration Canyon Road' for k in (0, -3)})[:3], sorted({(round(e['p'][0]), round(e['p'][2])) for e in j['edges'] if e['n'] == 'Emigration Canyon Road'})[-2:])
c = sum(len(e['p']) / 3 for e in j['edges']); print('points', c)

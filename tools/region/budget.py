"""What the wider map would weigh: measured on the prototype's net, multiplied by the formats of the plan. Estimates, not a build."""
import json, math, numpy as np
j = json.load(open('D:/rally/Getaway/tools/region/out/region_proto.json', encoding='utf8')); E = j['edges']; C = 512.; use = {}
tri = 0; km = 0
for e in E:
    p = np.array(e['p']).reshape(-1, 3); L = np.hypot(*np.diff(p[:, ::2], axis=0).T).sum(); km += L / 1000; rows = 7 if e['t'].startswith('motorway') else 5
    t = L / 10 * (rows - 1) * 2 + (L / 10 * 6 if e['t'].startswith('motorway') else 0)                                     # ribbon at 10 m steps, barrier 6 triangles a step
    tri += t
    for q in p: use.setdefault((math.floor(q[0] / C), math.floor(q[2] / C)), [0]); use[(math.floor(q[0] / C), math.floor(q[2] / C))][0] += t / len(p)
cells = set((a + i, b + k) for a, b in use for i in (-1, 0, 1) for k in (-1, 0, 1)); g = 512 // 16 + 1                                       # terrain only within one cell of a road
print(f'{km:.0f} km of ribbon, {tri/1e3:.0f} k triangles, {len(use)} cells of 512 m with road, {len(cells)} with terrain; heaviest road cell {max(v[0] for v in use.values()):.0f} triangles')
v = tri * .6; print(f'road vertices about {v/1e3:.0f} k x 16 bytes = {v*16/2**20:.1f} MB if ALL were resident'); print(f'terrain at 16 m: {g*g} vertices, {2*(g-1)**2} triangles a cell; x 12 bytes x {len(cells)} = {len(cells)*g*g*12/2**20:.1f} MB if ALL were resident; packed 1.2 bytes a height {len(cells)*g*g*1.2/2**20:.2f} MB')
R = 1500; k = math.ceil(math.pi * (R + 360) ** 2 / C ** 2); near = sorted((sum(use.get((a + i, b + q), [0])[0] for i in range(-3, 4) for q in range(-3, 4) if math.hypot(i, q) * C < R + 360) for a, b in use), reverse=True)
print(f'pool for {R} m round the car: {k} cells, terrain {k*g*g*12/2**20:.1f} MB + index {2*(g-1)**2*3*2/2**10:.0f} KB shared; roads in the densest place {near[0]/1e3:.0f} k triangles = {near[0]*.6*16/2**20+near[0]*3*2/2**20:.1f} MB')
for v in (40, 62, 80): print(f'at {v*3.6:.0f} km/h a new row of cells every {C/v:.1f} s')
for n, d in (('downtown to the airport', 11.5), ('downtown to I-15 / Antelope Drive', 41), ('Antelope Drive to the gate', 11.3), ('causeway', 11.6), ('downtown to Wendover exit 4', 187), ('Speedway Road', 8)): print(f'{n:36} {d:6.1f} km: ' + ', '.join(f'{d/s*60:.1f} min at {s} km/h' for s in (120, 170, 250)))
for d in (4e3, 14e3, 40e3, 180e3): print(f'float32 step at {d/1000:.0f} km: {np.spacing(np.float32(d))*1000:.2f} mm')

"""Pictures of landmark models: python tools/lmviews.py <sheet> id:side[:back] ...   side: from where one looks at it, n e s w ne se sw nw"""
import sys, gzip, json, subprocess, math
D = dict(n=(0, -1), s=(0, 1), e=(1, 0), w=(-1, 0), ne=(.7, -.7), se=(.7, .7), sw=(-.7, .7), nw=(-.7, -.7)); V = []
for a in sys.argv[2:]:
    p = a.split(':'); b = gzip.open(f'public/city/landmarks/{p[0]}.bin.gz').read(6000); n = int.from_bytes(b[:4], 'little'); h = json.loads(gzip.open(f'public/city/landmarks/{p[0]}.bin.gz').read()[4:4 + n])
    sx, sy, sz = h['size']; cx, cz = h['x'] + sx / 2, h['z'] + sz / 2; dx, dz = D[p[1]]; back = float(p[2]) if len(p) > 2 else max(22, .75 * max(sx, sz), 1.5 * sy)
    r = abs(dx) * sx / 2 + abs(dz) * sz / 2 + back; V.append(f"{cx + dx * r:.1f},{cz + dz * r:.1f},{cx:.1f},{cz:.1f},{max(2.5, .28 * sy):.1f},0,{h['ground'] - 1291:.1f}")
subprocess.run(['C:/Program Files/Git/bin/bash.exe', 'tools/views.sh', sys.argv[1], '1600x900', ''] + V)

# Retaining walls, sunken courts, loading ramps and deck edges: the walls that stand at the steps of the ground (public/city/steps.json, made by
# tools/city/steps.py from the 0.5 m lidar), one landmark an area. Lines and both ground levels: lidar. ASSUMED: that they are concrete with a joint every
# 3 m; the thickness; the batter; that a guard rail 1.07 m high stands on every wall with a drop of more than 0.76 m to which one can walk and on which the
# lidar shows no parapet (the building code asks for it; the lidar is too coarse to show a rail). Flights of steps are drawn by the game itself (city/dressing.ts).
import os, json, math
import numpy as np
from kit import *
mat('gwconc', (.335, .318, .280), .88, 'concrete', 3., course=60., block=3., joint=.022, js=.42, grime=.5); mat('gwcope', (.425, .405, .360), .8, 'concrete', 3., course=60., block=1.5, joint=.012, js=.3, grime=.3)
mat('gwrail', (.115, .118, .122), .45, 'metal', 2., metal=.5, grime=.15)
BASE = 1291.; KERB = .15                                                     # steps.json counts as CityQuery.base does: the ground one sees is a kerb's height higher
try: DATA = json.load(open(os.path.join(os.path.dirname(OUT), '..', 'steps.json'), encoding='utf8'))
except OSError: DATA = {}

def offsets(P, d, closed=False):
    """The line moved sideways by d (+: to the low side, on the right as one walks), mitred."""
    n = len(P); t = np.diff(P, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; m = np.stack([-t[:, 1], t[:, 0]], 1); a = np.vstack([m[-1:] if closed else m[:1], m]); b = np.vstack([m, m[:1] if closed else m[-1:]]); k = np.maximum(1 + (a * b).sum(1), .45); return P + (a + b) / k[:, None] * np.reshape(d, (-1, 1))
def strip(b, A, ya, B, yb, u, m, v=None, ao=None):
    """A band between two courses of points. Taken in the order foot, face, top, back (low side first) it looks outwards."""
    for i in range(len(A) - 1):
        q = [(A[i][0], ya[i], A[i][1]), (A[i + 1][0], ya[i + 1], A[i + 1][1]), (B[i + 1][0], yb[i + 1], B[i + 1][1]), (B[i][0], yb[i], B[i][1])]
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); l = np.linalg.norm(n)
        if l < 1e-7: n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[0])); l = np.linalg.norm(n)
        if l < 1e-7: continue
        n = tuple(n / l); w = v or (ya, yb); b.fan([q[3], q[2], q[1], q[0]], [(0, 1, 2), (0, 2, 3)], n, m, None, [(u[i], w[1][i]), (u[i + 1], w[1][i + 1]), (u[i + 1], w[0][i + 1]), (u[i], w[0][i])], ao)
def wall(b, q, y0):
    """From the low side: foot, face, coping, and on the high side as far as the ground slopes away under the line (half a metre)."""
    P = np.array(q['p'], float); hi, lo, top = (np.array(q[k], float) + KERB - y0 for k in ('hi', 'lo', 'top')); closed = len(P) > 3 and np.hypot(*(P[0] - P[-1])) < .05; w = q['w'] / 2; H = float((hi - lo).max())
    if b.lod and (H < 1. or len(P) < 2): return
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; O = lambda d: offsets(P, d, closed); foot = lo - .4; par = q.get('parapet'); lean = np.clip((hi - lo) * .09, .02, .24)
    c = .16; A, T = O(w + lean), O(w)                                       # the face leans back a little: so it hides the ground's own slope at its foot
    if b.lod: strip(b, A, foot, T, top, s, 'gwconc'); strip(b, T, top, O(-w - .2), top, s, 'gwcope'); return
    strip(b, A, foot, T, top - c, s, 'gwconc', ao=[1., 1., .8, .8])
    F = O(w + .045); strip(b, F, top - c, F, top, s, 'gwcope')                # the coping stands out a little; from below nobody looks at it
    if par:
        I = O(w - .30); E = O(w - .345); strip(b, F, top, E, top, s, 'gwcope', ([0] * len(s), [.4] * len(s))); strip(b, E, top, I, top - c, s, 'gwcope'); strip(b, I, top - c, I, hi + .03, s, 'gwconc'); back, yb = I, hi + .03
    else: back, yb = F, top
    R = O(-.72); strip(b, back, yb, R, yb, s, 'gwcope', ([0] * len(s), [.7] * len(s))); strip(b, R, yb, R, hi - .5, s, 'gwcope')
    if not closed:
        for i, e in ((0, -1), (-1, 1)):
            j = 1 if i == 0 else -2; t = (P[i] - P[j]) / (np.hypot(*(P[i] - P[j])) + 1e-9); ring = [(A[i], foot[i]), (T[i], top[i]), (O(w - .3)[i] if par else R[i], top[i])] + ([(O(w - .3)[i], yb[i]), (R[i], yb[i])] if par else []) + [(R[i], min(hi[i] - .5, foot[i])) ]
            b.fan([(p[0], y, p[1]) for p, y in ring], [(0, k, k + 1) for k in range(1, len(ring) - 1)], (t[0], 0., t[1]), 'gwconc', None, [(k * .2, y) for k, (p, y) in enumerate(ring)])
    G = []
    for i, j in q.get('rail', []):                                          # short gaps close, short pieces go
        if G and s[i] - s[G[-1][1]] < 3.: G[-1][1] = j
        else: G.append([i, j])
    for i, j in G:
        if s[j] - s[i] > 3.: rail(b, O(0.)[i:j + 1], top[i:j + 1])
def rail(b, P, y, h=1.07, step=2.4):
    """A plain steel guard: posts, a top rail and three thin bars."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; at = lambda u: (float(np.interp(u, s, P[:, 0])), float(np.interp(u, s, y)), float(np.interp(u, s, P[:, 1]))); up = lambda p, d: (p[0], p[1] + d, p[2])
    for i in range(len(P) - 1):
        a, c = at(s[i]), at(s[i + 1]); b.bar(up(a, h), up(c, h), .026, 'gwrail', 3)
        for k in range(3): flat(b, up(a, .2 + k * .28), up(c, .2 + k * .28), .02)
    n = max(1, round(s[-1] / step))
    for k in range(n + 1): p = at(s[-1] * k / n); b.bar(p, up(p, h), .024, 'gwrail', 3)
def flat(b, a, c, w):
    """A thin bar as one upright band seen from both sides."""
    q = [a, c, (c[0], c[1] + w, c[2]), (a[0], a[1] + w, a[2])]; l = math.hypot(c[0] - a[0], c[2] - a[2]) or 1; n = ((c[2] - a[2]) / l, 0., -(c[0] - a[0]) / l); b.quad(q, n, 'gwrail'); b.quad(q, tuple(-v for v in n), 'gwrail')
NAMES = dict(library='Walls round the Marriott Library', store='Walls by the Campus Store', stadium='Walls round Rice-Eccles Stadium')
def area(name):
    W = [q for q in DATA.get('walls', []) if q['area'] == name]; X = np.concatenate([np.array(q['p']) for q in W]); at = tuple(round(float(v)) + .0 for v in (X.min(0) + X.max(0)) / 2)
    y0 = math.floor(min(min(q['lo']) for q in W) - 2.5)                      # so low that nothing of it counts as standing on the ground: kit.foot leaves it alone
    def fn(b): b.m = 'gwconc'; b.small = .4; [wall(b, q, y0) for q in W]
    # outline: what stood there is cleared inside it. A wall clears nothing: a sliver under its own coping
    p, r = W[0]['p'][0], W[0]['p'][1]; l = math.dist(p, r); u = ((r[0] - p[0]) / l * .1, (r[1] - p[1]) / l * .1); sl = [(p[0], p[1]), (p[0] + u[0], p[1] + u[1]), (p[0] - u[1], p[1] + u[0])]
    return dict(id='walls_' + name, name=NAMES.get(name, 'Walls: ' + name), at=at, ground=BASE + y0, fn=fn, flood=(0, 0, 0), refs=[], outline=[sl])
LANDMARKS = [area(n) for n in dict.fromkeys(q['area'] for q in DATA.get('walls', []))]

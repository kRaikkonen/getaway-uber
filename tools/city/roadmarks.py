# Signs painted on the road, in the shapes and sizes of the American manual (MUTCD chapter 3): lane arrows, ONLY and BUS ONLY, the bicycle of the
# cycle lanes and the "sharrow" (bicycle under two chevrons) of shared lanes. Where: osm turn:lanes, cycleway*, lanes:bus; how far apart: the manual's rule.
import numpy as np, math, collections
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
import scene, exact
from layout import frame

def bar(a, b, w0, w1=None):
    """A stroke from a to b, w0 wide at a, w1 at b."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.hypot(*d); n = np.array([-d[1], d[0]]); w1 = w0 if w1 is None else w1
    return [tuple(a - n * w0 / 2), tuple(b - n * w1 / 2), tuple(b + n * w1 / 2), tuple(a + n * w0 / 2)]
def bow(P, w): return [bar(a, b, w) for a, b in zip(P[:-1], P[1:])]
def mirror(S): return [[(-x, y) for x, y in p] for p in S]
def shift(S, dx, dy): return [[(x + dx, y + dy) for x, y in p] for p in S]
# x to the right, y the way of travel, from the foot of the sign, metres
THROUGH = [bar((0, 0), (0, 1.75), .14), [(-.28, 1.70), (.28, 1.70), (0, 2.90)]]
HOOK = bow([(-.24, 1.25), (-.20, 1.52), (-.08, 1.72), (.10, 1.80)], .15)
RIGHT = [bar((-.24, 0), (-.24, 1.28), .14)] + HOOK + [[(.08, 1.40), (.08, 2.22), (.62, 1.81)]]
LONG = [bar((0, 0), (0, 2.70), .14), [(-.28, 2.65), (.28, 2.65), (0, 3.86)]]
BRANCH = shift(HOOK + [[(.08, 1.40), (.08, 2.22), (.62, 1.81)]], .24, -.30)
ARROWS = {('through',): THROUGH, ('right',): RIGHT, ('left',): mirror(RIGHT), ('right', 'through'): LONG + BRANCH, ('left', 'through'): LONG + mirror(BRANCH), ('left', 'right'): [bar((0, 0), (0, 1.28), .14)] + shift(HOOK + [[(.08, 1.40), (.08, 2.22), (.62, 1.81)]], .24, 0) + mirror(shift(HOOK + [[(.08, 1.40), (.08, 2.22), (.62, 1.81)]], .24, 0)), ('left', 'right', 'through'): LONG + BRANCH + mirror(BRANCH)}
W_, H_ = .40, 2.44                                                               # a letter: eight feet long, drawn out for the driver's flat view
def letters(word):
    s, h = .095, .22; x0, x1, y0, y1 = s / 2, W_ - s / 2, h / 2, H_ - h / 2; m = H_ / 2; v = lambda x, a, b: bar((x, a), (x, b), s); r = lambda y, a=0., b=W_: bar((a, y), (b, y), h)
    F = dict(O=[v(x0, h, H_ - h), v(x1, h, H_ - h), r(y0, .03, W_ - .03), r(y1, .03, W_ - .03)], N=[v(x0, 0, H_), v(x1, 0, H_), bar((x0, H_), (x1, 0), s)], L=[v(x0, 0, H_), r(y0, s)], Y=[bar((x0, H_), (W_ / 2, 1.05), s), bar((x1, H_), (W_ / 2, 1.05), s), v(W_ / 2, 0, 1.08)],
             B=[v(x0, 0, H_), r(y0, s, W_ - .04), r(m, s, W_ - .04), r(y1, s, W_ - .04), v(x1, .15, m - .08), v(x1, m + .08, H_ - .15)], U=[v(x0, h, H_), v(x1, h, H_), r(y0, .03, W_ - .03)], S=[r(y0, 0, W_ - .04), r(m, .04, W_ - .04), r(y1, .04, W_), v(x0, m, H_ - .15), v(x1, .15, m)])
    gap = .14; L = len(word) * W_ + (len(word) - 1) * gap; return [q for i, c in enumerate(word) for q in shift(F[c], i * (W_ + gap) - L / 2, 0)]
def wheel(cx, cy, a, b, w, n=9):
    P = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    return [[(cx + p[0] * a, cy + p[1] * b), (cx + q[0] * a, cy + q[1] * b), (cx + q[0] * (a - w), cy + q[1] * (b - w * 1.5)), (cx + p[0] * (a - w), cy + p[1] * (b - w * 1.5))] for p, q in zip(P[:-1], P[1:])]
def cycle():
    """Seen from the side, a metre wide and drawn out to 1.8 m."""
    l, r, c, s = (-.29, .38), (.29, .38), (-.02, .38), (-.11, 1.28); w = .06
    return wheel(*l, .225, .385, .06) + wheel(*r, .225, .385, .06) + [bar(l, c, w), bar(c, s, w), bar(l, (-.09, 1.12), w), bar((-.09, 1.12), (.19, 1.12), .08), bar(c, (.2, 1.12), w), bar(r, (.17, 1.45), w), bar((-.20, 1.34), (-.02, 1.34), .11), bar((.10, 1.50), (.31, 1.50), .10)]
CYCLE = cycle()
def chevron(y): return [bar((-.50, y), (.0, y + .42), .17), bar((.50, y), (.0, y + .42), .17)]
SHARROW = CYCLE + chevron(1.86) + chevron(2.26)
BIKE_ARROW = shift([bar((0, 0), (0, 1.05), .10), [(-.2, 1.0), (.2, 1.0), (0, 1.83)]], 0, 3.0)

def put(out, S, c, f, n, col=0):
    """A sign lying at c (the middle of its foot), read when driving along f; n: to the driver's right."""
    for p in S: out.append(([tuple(c + n * x + f * y) for x, y in p], col))

def lane_signs(e, q, s0, sg, mids, lane, out, stat):
    """The arrows (and ONLY) in front of a stop line. lane: osm's turn for each lane, from the street's middle outwards or None."""
    L = e['len']
    for v, m in zip(lane, mids):
        k = tuple(sorted({'left' if 'left' in d else 'right' if 'right' in d else 'through' for d in v.split(';') if d and d != 'none'}))
        if k not in ARROWS: continue
        only = k in (('right',),) and len(mids) > 1                                       # a lane for right turns alone at the kerb: arrow, ONLY, arrow
        for back, S in ((9.5, ARROWS[k]), (27., ARROWS[k])) + (((18.2, letters('ONLY')),) if only else ()):
            if s0 + back > L * .5: continue
            c, t, n = frame(e, s0 + back if q == 0 else L - s0 - back, sg); put(out, S, c + n * m, t if q else -t, n); stat['only' if S is not ARROWS[k] else 'arrow ' + '+'.join(k)] += 1

def tapers(st):
    """The lines of streets.tapers in paint: [(quad, 0 white | 1 yellow)]."""
    from streets import DOUBLE, TURN_L, TURN_R, DASH, YDASH, YSOLID
    out = []
    for e in st['edges'] + st['stubs']:
        for end, (T, lines) in e.get('taper', {}).items():
            L = e['len']; a = e['trim'][0]; swing = lambda s, W: (lambda q: q * q * (3 - 2 * q))(np.clip(1 - (s if end == 0 else L - s) / W, 0, 1)); s0, s1 = (0., T) if end == 0 else (L - T, L)
            def strip(o0, o1, u, v, col, w=.055):                                            # from u to v along the street
                n = max(1, math.ceil((v - u) / 3.)); P = []
                for s in np.linspace(u, v, n + 1): c, t, nn = frame(e, float(s), 1); o = o0 + (o1 - o0) * float(swing(s, W)); P.append((c + nn * (o - w), c + nn * (o + w)))
                out.extend(([tuple(p[0]), tuple(p[1]), tuple(q[1]), tuple(q[0])], col) for p, q in zip(P[:-1], P[1:]))
            def dashes(o0, o1, col):                                                    # in step with the table's: 3.05 m of every 12.2, counted from where the street's strip begins
                k = math.floor((s0 - a) / 12.2)
                while a + 12.2 * k < s1:
                    u, v = max(s0, a + 12.2 * k), min(s1, a + 12.2 * k + 3.05); k += 1
                    if v - u > .2: strip(o0, o1, u, v, col)
            for t, o0, o1, W in lines:
                if t == DOUBLE: [strip(o0 + d, o1 + d, s0, s1, 1) for d in (-.13, .13)]
                elif t in (TURN_L, TURN_R): d = -.13 if t == TURN_L else .13; strip(o0 + d, o1 + d, s0, s1, 1); dashes(o0 - d, o1 - d, 1)
                elif t in (DASH, YDASH): dashes(o0, o1, int(t == YDASH))
                else: strip(o0, o1, s0, s1, int(t == YSOLID))
    return out

def along(st, say):
    """Bicycles in cycle lanes, sharrows in shared lanes, BUS ONLY: after every crossing and then every 90 m."""
    out = []; stat = collections.Counter(); Z = [z[0].buffer(3.) for z in st['zebra']]; ZT = STRtree(Z) if Z else None
    for e in st['edges'] + st['stubs']:
        if e['m']['t'] == 'alley' or not e['lay'] or e['len'] < 30: continue
        y = e['lay']; L = e['len']; tags = y['tags']; a, b = e['trim']; M = e['marks']
        for sg in (1, -1):
            if not (y['f'] if sg > 0 else y['b']): continue
            lane = None
            for o, k in M:                                                             # the cycle lane lies between its two lines
                if k != 6 or (y['f'] and y['b'] and o * sg < 0): continue
                p = min((u for u, kk in M if kk == 5), key=lambda u: abs(u - o), default=None)
                if p is not None and .9 < abs(p - o) < 3: lane = ((p + o) / 2 * (sg if y['f'] and y['b'] else sg), CYCLE + BIKE_ARROW, 'bicycle')
            shared = any(v == 'shared_lane' for t in tags for k, v in t.items() if k.startswith('cycleway') and ':' not in k[9:].replace('left', '').replace('right', '').replace('both', ''))
            if lane is None and shared and not any(k == 6 for _, k in M):
                try: mids, w = scene.lanes_of(e, sg)
                except Exception: continue
                lane = (max(mids), SHARROW, 'sharrow')
            if lane is None and any(t.get('lanes:bus') == '1' for t in tags):
                try: lane = (max(scene.lanes_of(e, sg)[0]), letters('BUS') + shift(letters('ONLY'), 0, 4.9), 'bus only')
                except Exception: pass
            if lane is None: continue
            m, S, name = lane; s = (a if sg > 0 else b) + 9.; end = L - (b if sg > 0 else a) - 14.
            while s < end:
                c, t, n = frame(e, s if sg > 0 else L - s, sg); f = t * sg; p = Point(c + n * m); u = s if sg > 0 else L - s; s += 90.
                if any((u if q == 0 else L - u) < T + 3 for q, (T, _) in e.get('taper', {}).items()): s -= 85.; continue
                if exact.inside(p.x, p.y): continue
                if ZT is None or not len(ZT.query(p.buffer(3.5), predicate='intersects')): put(out, S, c + n * m, f, n); stat[name] += 1
    say('signs on the road', dict(stat)); st['fprov_signs'] = {k: int(v) for k, v in stat.items()}; return out

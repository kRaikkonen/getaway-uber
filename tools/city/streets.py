# The streets from facts: kerb lines and medians from the lidar ground (kerbs.py), lanes, turns, one-ways, parking, cycle lanes and
# crossings from OSM's tags. Works on the edges of roads.py.
import numpy as np, math, collections, re
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
import geo, kerbs, roads as R, layout as Y
from layout import F
from kerbs import U, MID

def num(t, k, d=None):
    try: return int(float(str(t.get(k)).split(';')[0]))
    except Exception: return d

def fit_kerbs(edges, say):
    """Width and middle of every street from its kerbs; crossings move with them."""
    src = collections.Counter(); ref = collections.defaultdict(list)
    for e in edges:
        if e['m']['t'] == 'alley' or e.get('ring'): continue
        s, L, R_, a, b = kerbs.measure(e['p'], e['w'], clear=e['m']['sep'] / 2 + 1.2 if e['m'].get('dual', 0) > .5 else 0.); k = (s > e['w'] * .5 + 6) & (s < e['len'] - e['w'] * .5 - 6)
        if k.sum() < 4: k = np.ones(len(s), bool)
        l, r = L[k], R_[k]; ok = np.isfinite(l).mean() > .4 and np.isfinite(r).mean() > .4 and k.sum() >= 5; e['kerb'] = None
        if ok:
            l, r = np.nanmedian(l), np.nanmedian(r); sp = np.nanpercentile(np.abs(L[k] - l), 60) + np.nanpercentile(np.abs(R_[k] - r), 60)
            if 5.5 < r - l < 42 and sp < 3.2: e['kerb'] = (float(l), float(r)); ref[(e['m']['n'], e['m']['t'])].append((r - l, e['len']))
    for e in edges:
        if e['m']['t'] == 'alley' or e.get('ring'): e['shift'] = 0.; continue
        if e['kerb']: l, r = e['kerb']; e['w'] = round((r - l) * 4) / 4; e['shift'] = (l + r) / 2; src['lidar'] += e['len']
        else:
            v = ref.get((e['m']['n'], e['m']['t'])) if e['m']['n'] else None; e['shift'] = 0.
            if v: e['w'] = round(float(np.median([q[0] for q in v])) * 4) / 4; src['same street'] += e['len']
            else: src['default'] += e['len']
    say('street widths by', {k: f'{v / sum(src.values()):.0%}' for k, v in src.items()}); return src

def move_nodes(pos, edges):
    at = collections.defaultdict(list)
    for e in edges:
        p = np.asarray(e['p'], float)
        for k, d in ((e['a'], p[min(4, len(p) - 1)] - p[0]), (e['b'], p[-1] - p[-min(5, len(p))])): d = d / (np.hypot(*d) or 1); at[k].append((np.array([-d[1], d[0]]), e['shift'], e['w'] if e['m']['t'] != 'alley' else .3))
    mv = {}
    for k, l in at.items():
        A = np.array([n * math.sqrt(w) for n, s, w in l] + [[.6, 0], [0, .6]]); b = np.array([s * math.sqrt(w) for n, s, w in l] + [0, 0]); d = np.linalg.lstsq(A, b, rcond=None)[0]; mv[k] = d if np.hypot(*d) < 5 else d * 5 / np.hypot(*d)
    for k, d in mv.items(): pos[k] = np.asarray(pos[k], float) + d
    for e in edges:
        p = np.asarray(e['p'], float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); t = (s / s[-1])[:, None]; q = p + mv[e['a']] * (1 - t) + mv[e['b']] * t
        chord = q[-1] - q[0]; L = np.hypot(*chord); dev = np.abs((p - p[0]) @ np.array([-(p[-1] - p[0])[1], (p[-1] - p[0])[0]]) / (np.hypot(*(p[-1] - p[0])) or 1)).max()
        e['p'] = np.array(R.densify([tuple(q[0]), tuple(q[-1])], 6)) if dev < .3 and e['a'] != e['b'] and L > 1 else q; e['len'] = LineString(e['p']).length

def median(e):
    """The two kerbs of a raised median, metres from the street's middle, or None."""
    if e['m'].get('dual', 0) < .5 or e['len'] < 48: return None
    s, c, t, nn = kerbs.sections(e['p']); H = kerbs.profile(c, nn); k = (s > 17) & (s < e['len'] - 17)
    if k.sum() < 4: return None
    H = H[k] - np.median(H[k][:, MID - 8:MID + 9], axis=1)[:, None]; got = []
    for q in np.array_split(np.arange(len(H)), max(1, len(H) // 8)):
        h = np.median(H[q], 0); g = h[3:] - h[:-3]; g = np.concatenate([[0, 0], g, [0]]); up = [(g[j], U[j] - .125) for j in range(MID - 32, MID + 14)]; dn = [(-g[j], U[j] - .125) for j in range(MID - 14, MID + 33)]
        # kerb-like: steeper than the street itself by 5 cm over 0.75 m
        ups = [u for v, u in up if v > .055]; dns = [u for v, u in dn if v > .055]; best = None
        for a in ups:
            for b in dns:
                if 1.5 < b - a < 13:
                    v = g[int(round((a + 26.125) / .25))] - g[int(round((b + 26.125) / .25))]; mid = h[(U > a + .6) & (U < b - .6)]
                    if best is None or v > best[0]: best = (v, a, b)
        if best and best[0] > .15: got.append(best[1:])
    if len(got) < .55 * max(1, len(H) // 8): return None
    a, b = np.median(got, 0); return (float(a) + .1, float(b) - .1) if b - a > 1.8 else None

LANE = 3.35
def facts(edges, say):
    """Lane layout of every edge from the OSM ways that run in it. e['lay']: marks [(offset from the middle, kind)], forward and backward lanes."""
    W = []; seen = set()
    for q in geo.elements('street'):
        t = q['tags']
        if q['type'] != 'way' or t.get('highway') not in ('primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'trunk', 'living_street') or q['id'] in seen: continue
        a = geo.line(q); seen.add(q['id'])
        if len(a) > 1: W.append((LineString(a), t))
    T = STRtree([w[0] for w in W]); src = collections.Counter()
    for e in edges:
        if e['m']['t'] == 'alley': e['lay'] = None; continue
        l = LineString(e['p']); hw = e['w'] / 2; fw, bw, both, ways = [], [], [], []
        for f_ in (.3, .5, .7):
            c, tt, n = Y.frame(e, l.length * f_, 1); probe = LineString([tuple(c - n * (hw + 5)), tuple(c + n * (hw + 5))])
            for j in T.query(probe):
                g, t = W[j]; x = g.intersection(probe)
                if x.is_empty or x.geom_type != 'Point': continue
                sj = g.project(x); a, b = g.interpolate(max(0, sj - 2)), g.interpolate(min(g.length, sj + 2)); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d) or 1; al = float(d @ tt)
                if abs(al) < .8: continue
                off = float((np.array([x.x, x.y]) - c) @ n); one = t.get('oneway') in ('yes', '1', '-1'); ways.append((j, al > 0, one, off, t))
        u = {j: (al, one, off, t) for j, al, one, off, t in ways}; F1 = B1 = C1 = 0; oneway = None; turn = {1: None, -1: None}; park = {1: None, -1: None}; bike = {1: False, -1: False}
        ones = [(al, off, t) for al, one, off, t in u.values() if one]; two = [(al, off, t) for al, one, off, t in u.values() if not one]
        def side(t, sg, same):                                                       # tags of a way side, sg +1: our right-hand side
            s_ = 'right' if (sg > 0) == same else 'left'; p = t.get('parking:' + s_) or t.get('parking:both'); b = any((t.get(k) or '') in ('lane', 'track') for k in ('cycleway', 'cycleway:both', 'cycleway:' + s_)); return p, b
        if two:
            al, off, t = max(two, key=lambda q: num(q[2], 'lanes', 0)); n = num(t, 'lanes', 0); f, b, c_ = num(t, 'lanes:forward'), num(t, 'lanes:backward'), num(t, 'lanes:both_ways', 0)
            if n or f:
                f = f if f is not None else (n - c_) // 2 if n > 1 else 1; b = b if b is not None else max(n - c_ - f, 0) if n > 1 else 1; F1, B1, C1 = (f, b, c_) if al else (b, f, c_); src['tags'] += e['len']
            for sg in (1, -1): park[sg], bike[sg] = side(t, sg, al)
            turn[1 if al else -1] = t.get('turn:lanes:forward'); turn[-1 if al else 1] = t.get('turn:lanes:backward')
        elif ones:
            for al, off, t in ones:
                n = num(t, 'lanes', 0) or 2; sg = 1 if al else -1; turn[sg] = t.get('turn:lanes'); p, b = side(t, 1, True); park[sg] = p; bike[sg] = b
                if al: F1 = max(F1, n)
                else: B1 = max(B1, n)
            src['tags'] += e['len']
            if not (any(a for a, *_ in ones) and any(not a for a, *_ in ones)): oneway = 1 if ones[0][0] else -1
        guess = False
        if not F1 and not B1: F1 = B1 = 1; src['default (one lane each way)'] += e['len']; guess = True
        e['lay'] = dict(f=F1, b=B1, c=C1, oneway=oneway, turn=turn, park=park, bike=bike, guess=guess, tags=[t for *_, t in u.values()][:1])
    say('lanes by', {k: f'{v / sum(src.values()):.0%}' for k, v in src.items()}); return src

# kinds of painted lines
DOUBLE, TURN_L, TURN_R, DASH, SOLID, BIKE, YDASH, YSOLID = 1, 2, 3, 4, 5, 6, 7, 8
def marks(e):
    """Painted lines across the street: offsets from its middle (+ right of a->b)."""
    y = e['lay']; hw = e['w'] / 2; bed = e.get('bed'); out = []; e['mid'] = 0.      # mid: where the line between the two directions lies
    if y is None: return out
    f, b, c = y['f'], y['b'], y['c']; kindp = lambda sg: y['park'][sg] in ('lane', 'yes', 'street_side'); res = e['m']['t'] in ('residential', 'unclassified') and y['guess']
    if res or (e['w'] < 9.5 and f + b <= 2): return out
    if f and b:                                                                      # both ways: from the middle outwards
        if f != b and not bed and not c:                                             # a turning lane more on one side: the double line stands off the middle, by half a lane (so on State Street, 200 South, 200 East in the photo)
            bk = {sg: 1.6 if y['bike'][sg] else 0. for sg in (1, -1)}; pk = {sg: 2.4 if kindp(sg) else 0. for sg in (1, -1)}; room = e['w'] - .9; lw = lambda: (room - sum(bk.values()) - sum(pk.values())) / (f + b)
            if lw() < 2.75: pk = {1: 0., -1: 0.}
            if lw() < 2.75: bk = {1: 0., -1: 0.}
            while lw() < 2.6 and max(f, b) > 1: f, b = (f - 1, b) if f > b else (f, b - 1)
            q = min(lw(), 3.6); m = e['mid'] = (b - f) * q / 2; out.append((m, DOUBLE))
            for sg, n in ((1, f), (-1, b)):
                out += [(m + sg * q * k, DASH) for k in range(1, n)]; u = m + sg * q * n
                if bk[sg]: out += [(u, SOLID), (u + sg * bk[sg], BIKE)]
                elif hw - abs(u) > 1.9: out.append((u, SOLID))
            return sorted(out)
        if bed: m = 0.; out += [(bed[0] - .12, YSOLID), (bed[1] + .12, YSOLID)]
        elif c: m = 1.75; out += [(-m, TURN_L), (m, TURN_R)]
        else: m = 0.; out.append((0., DOUBLE))
        for sg, n in ((1, f), (-1, b)):
            if bed: m = max(0., (bed[1] if sg > 0 else -bed[0]) + .12)
            room = hw - m - .45; bk = 1.6 if y['bike'][sg] else 0.; pk = 2.4 if kindp(sg) else 0.; lw = (room - bk - pk) / n
            if lw < 2.75 and pk: pk = 0.; lw = (room - bk) / n
            if lw < 2.75 and bk: bk = 0.; lw = room / n
            if lw < 2.6: n = max(1, int(room / 2.9)); lw = room / n
            lw = min(lw, 3.6); u = m
            for k in range(1, n): out.append((sg * (m + lw * k), DASH))
            u = m + lw * n
            if bk: out += [(sg * u, SOLID), (sg * (u + bk), BIKE)]; u += bk
            if hw - u > 1.9: out.append((sg * u, SOLID)) if not bk else None
    else:                                                                            # one way
        n = f or b; sg = 1 if f else -1; bk = 1.6 if y['bike'][sg] else 0.; pk = 2.4 if kindp(sg) else 0.; room = e['w'] - .9; lw = (room - bk - pk) / n
        if lw < 2.7: pk = 0.; lw = (room - bk) / n
        if lw < 2.6: n = max(1, int(room / 2.9)); lw = room / n
        lw = min(lw, 3.7); left = -sg * (hw - .45)
        if bed and sg * (bed[0] + bed[1]) < 0: left = (bed[1] + .12) if sg > 0 else (bed[0] - .12); out.append((left, YSOLID)); room = hw - .45 - abs(left) if left * sg > 0 else hw - .45 + abs(left); lw = min(room / max(1, int(room / 2.9)), 3.7); n = max(1, int(room / 2.9)); bk = 0.
        for k in range(1, n): out.append((left + sg * lw * k, DASH))
        u = left + sg * lw * n
        if bk: out += [(u, SOLID), (u + sg * bk, BIKE)]
        elif abs(sg * hw - u) > 1.9: out.append((u, SOLID))
    return sorted(out)

def joints(E):
    """Where a street goes on without a crossing (two pieces, one line): [(piece, its end 0|1, other piece, its end)]."""
    at = collections.defaultdict(list); out = []
    for e in E:
        if e['m']['t'] != 'alley': at[e['a']].append((e, 0)); at[e['b']].append((e, 1))
    for l in at.values():
        if len(l) != 2 or l[0][0] is l[1][0]: continue
        (e, i), (o, j) = l; p, q = [np.asarray(v['p'])[::-1] if k == 0 else np.asarray(v['p']) for v, k in l]; u, v = p[-1] - p[-2], q[-1] - q[-2]
        if abs(e['w'] - o['w']) < 1.1 and u @ v < -.97 * np.hypot(*u) * np.hypot(*v): out.append((e, i, o, j))
    return out

def pair(A, B):
    """Which line of A goes on as which of B: [(index, index)]. The yellow ones to the nearest, the white ones on either side in their order, none further than 2.7 m."""
    Y_ = (DOUBLE, TURN_L, TURN_R, YDASH, YSOLID); ya, yb = [[k for k, (o, t) in enumerate(M) if t in Y_] for M in (A, B)]; out = []
    if ya and yb: out = list(zip(ya, yb)) if len(ya) == len(yb) else [(min(ya, key=lambda k: abs(A[k][0] - B[j][0])), j) for j in yb] if len(ya) < len(yb) else [(k, min(yb, key=lambda j: abs(A[k][0] - B[j][0]))) for k in ya]
    if ya and yb and len(ya) == 2 and len(yb) == 1 and A[ya[0]][1] in (TURN_L, TURN_R): out = [min(out, key=lambda q: abs(A[q[0]][0] - B[q[1]][0]))]   # the far line of a middle lane goes on, the near one ends where the turning lane begins
    side = lambda M, y, s: [k for k, (o, t) in enumerate(M) if t not in Y_ and (not y or (o > M[y[-1]][0] if s else o < M[y[0]][0]))]
    for s in ((0, 1) if ya and yb else (1,)):
        a, b = side(A, ya if yb else [], s), side(B, yb if ya else [], s); best = {}
        def go(i, j):
            if i == len(a) or j == len(b): return 0., ()
            if (i, j) not in best:
                c = [go(i + 1, j), go(i, j + 1)]; d = abs(A[a[i]][0] - B[b[j]][0])
                if d < 2.7 and (A[a[i]][1] == BIKE) == (B[b[j]][1] == BIKE): v, l = go(i + 1, j + 1); c.append((v - 4. + d + (0. if A[a[i]][1] == B[b[j]][1] else 3. if any(t == BIKE for _, t in A) else .6), ((a[i], b[j]),) + l))
                best[i, j] = min(c, key=lambda q: q[0])
            return best[i, j]
        out += go(0, 0)[1]
    return sorted(set(out))

def tapers(E, say):
    """Two pieces of one street with their lines at different places: on the piece with fewer lines they swing over before the joint. e['taper'][end] = (length, [(kind, from, to, over which length)])."""
    n = 0; far = 0.; J = joints(E); on = {(id(e), i) for q in J for e, i in (q[:2], q[2:])}; steep = []
    for e in E: e['taper'] = {}
    for e in E:                                                                    # a piece too short to swing over in takes the lanes of its neighbour with the turning lane
        l = [(q[2:] if q[0] is e else q[:2], q[1] if q[0] is e else q[3]) for q in J if e is q[0] or e is q[2]]
        if len(l) != 2 or e['len'] > 25 or e.get('hand') or e.get('bed'): continue
        (o, j), i = max(l, key=lambda q: (len(q[0][0]['marks']), q[0][0]['len']))
        if o.get('bed') or o.get('hand') or len(o['marks']) <= len(e['marks']): continue
        y = dict(o['lay']); s = 1 if i != j else -1
        if s < 0: y['f'], y['b'] = y['b'], y['f']; y.update({k: {1: y[k][-1], -1: y[k][1]} for k in ('turn', 'park', 'bike')})
        e['lay'] = dict(y, turn={1: None, -1: None}); e['mid'] = s * o.get('mid', 0.); e['marks'] = sorted((s * a, {TURN_L: TURN_R, TURN_R: TURN_L}.get(t, t) if s < 0 else t) for a, t in o['marks'])
    room = lambda e, i: e['len'] - (e['taper'][1 - i][0] + 4. if 1 - i in e['taper'] else 6. if (id(e), 1 - i) in on else e['w'] / 2 + 24.)      # up to the lines before the crossing at the other end
    for e, i, o, j in J:
        M = lambda v, s: sorted((s * a, {TURN_L: TURN_R, TURN_R: TURN_L}.get(t, t) if s < 0 else t) for a, t in v['marks'])
        if len(e['marks']) > len(o['marks']) or len(e['marks']) == len(o['marks']) and e['len'] < o['len']: e, i, o, j = o, j, e, i
        if e.get('hand') or o.get('hand') or not e['marks'] or not o['marks']: continue
        A, B = M(e, 1), M(o, 1 if i != j else -1); P = pair(A, B); d = max([abs(A[a][0] - B[b][0]) for a, b in P] or [0])
        if d < .12: continue
        T = max(10., d * (20. if e['m']['t'] in ('primary', 'secondary') else 15.))      # 1.8 m in 27 m at 30 mph, in 36 m at 35 (the manual's W S^2 / 60)
        if room(e, i) < T * .8 and room(o, j) > room(e, i):                            # too short a piece: on the other one
            e, i, o, j = o, j, e, i; A, B = M(e, 1), M(o, 1 if i != j else -1); P = pair(A, B)
        T = min(T, max(room(e, i), e['len'] * .4)); steep += [(e['m']['n'], *np.round(e['p'][-i]).astype(int).tolist(), round(d, 1), round(T))] if d / T > .11 else []
        L = [(A[a][1], A[a][0], B[b][0], min(T, 13.) if e.get('bed') and A[a][1] == YSOLID else T) for a, b in P]      # beside a raised median (it ends 15 m before the joint) not sooner
        for k, (a, t) in enumerate(A):                                             # what does not go on runs straight to the joint, if the others leave it the room
            if all(k != q for q, _ in P) and all(min(abs(a - f - (u - f) * q) for q in (0, .5, 1)) > 1.2 for _, f, u, _ in L): L.append((t, a, a, T))
        e['taper'][i] = (T, L); n += 1; far = max(far, d)
    say('lines that swing over where a street changes its lanes', n, 'by up to', round(far, 1), 'm; sharper than usual', steep)

def split_medians(pos, edges, say):
    """A street with a raised median becomes a pair of one-way edges between the same crossings."""
    out = []; isles = []; n = 0
    for e in edges:
        m = e['plat'] if e.get('plat') else median(e) if e['m']['t'] != 'alley' and not e.get('ring') and not e.get('trax') else None; hw = e['w'] / 2
        if not m or m[0] < -hw + 3.2 or m[1] > hw - 3.2: out.append(e); continue
        m = (max(m[0], -hw + 5.2), min(m[1], hw - 5.2))                                # a carriageway cars and police can use; the island gives way
        if m[1] - m[0] < .8: out.append(e); continue
        l = LineString(e['p']); L = l.length; n += 1; e['med'] = m; ends = 15.; q = []
        for s in np.arange(ends, L - ends + .1, 6): c, t, nn = Y.frame(e, s, 1); q.append((c + nn * m[0], c + nn * m[1]))
        ring = [tuple(a) for a, _ in q] + [tuple(b) for _, b in q[::-1]]
        if len(q) >= 2 and not e.get('plat'): isles.append(Polygon(ring).buffer(-.35, join_style='round').buffer(.35, quad_segs=5))
        for sg in (1, -1):
            u0, u1 = (m[1], hw) if sg > 0 else (-hw, m[0]); mid = (u0 + u1) / 2; w = u1 - u0; p = []
            for s in np.arange(0, L + .1, 3.):
                s = min(s, L); k = min(1, min(1e3 if e['a'] in e.get('cutn', ()) else s, 1e3 if e['b'] in e.get('cutn', ()) else L - s) / 13.); k = k * k * (3 - 2 * k); c, t, nn = Y.frame(e, s, 1); p.append(c + nn * mid * k)
            if e['b'] not in e.get('cutn', ()): p[-1] = np.asarray(e['p'][-1], float)
            p = np.array(p); y = dict(e['lay']); y['f'], y['b'], y['c'] = (y['f'] or 1, 0, 0) if sg > 0 else (y['b'] or 1, 0, 0); y['oneway'] = 1; y['turn'] = {1: e['lay']['turn'][sg], -1: None}; y['park'] = {1: e['lay']['park'][sg], -1: None}; y['bike'] = {1: e['lay']['bike'][sg], -1: False}
            g = dict(e, p=p if sg > 0 else p[::-1], a=e['a'] if sg > 0 else e['b'], b=e['b'] if sg > 0 else e['a'], w=round(w * 4) / 4, lay=y, half=sg, m=dict(e['m'], dual=0)); g['len'] = LineString(g['p']).length; out.append(g)
    say('streets with a raised median', n); return cut_nodes(pos, out, say), isles

def cut_nodes(pos, E, say):
    """A crossing at a platform: each side of the street gets its own, and a lane joins the side it lies on."""
    K = {k for e in E for k in e.get('cutn', ())}
    for k in K:
        c = np.asarray(pos[k], float); at = [(e, i) for e in E for i in (0, -1) if e['a' if i == 0 else 'b'] == k]; H = [(e, i) for e, i in at if e.get('half') and k in e['cutn']]; q = np.asarray(H[0][0]['p'][H[0][1]]) - c; n = q / np.hypot(*q); new = {}
        for s in (1, -1): P = [e['p'][i] for e, i in H if s * ((e['p'][i] - c) @ n) > 0]; new[s] = np.mean(P, 0); pos[(k, 'side', s)] = new[s]
        for e, i in at:
            p = np.asarray(e['p'], float); p = p if i == 0 else p[::-1]; h = any(e is f and i == j for f, j in H)
            s = 1 if ((p[0] if h else np.asarray(LineString(p).interpolate(min(12., LineString(p).length / 2)).coords[0])) - c) @ n > 0 else -1
            if not h: far = s * ((p - c) @ n) > s * ((new[s] - c) @ n) + 1.; p = p[max(1, int(np.argmax(far)) if far.any() else len(p) - 1) - 1:].copy()
            p[0] = new[s]; e['p'] = p if i == 0 else p[::-1]; e['a' if i == 0 else 'b'] = (k, 'side', s)
        del pos[k]
    # what is only a bend now is no crossing: the two pieces are one street again
    for k in [(k, 'side', s) for k in K for s in (1, -1)]:
        at = [e for e in E if k in (e['a'], e['b'])]; u = [e for e in at if e['b'] == k]; v = [e for e in at if e['a'] == k]
        if len(at) != 2 or len(u) != 1 or not u[0].get('half') or not v[0].get('half'): continue
        u, v = u[0], v[0]; big = u if u['len'] > v['len'] else v; g = dict(big, a=u['a'], b=v['b'], p=np.vstack([u['p'], v['p'][1:]]), w=min(u['w'], v['w'])); g['lay'] = dict(big['lay'], turn=v['lay']['turn']); E = [e for e in E if e is not u and e is not v] + [g]; del pos[k]
    for e in E: e['len'] = LineString(e['p']).length
    say('crossings cut in two by a platform', len(K)); return E

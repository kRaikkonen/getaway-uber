# University of Utah, the south campus. Plans: OSM moved onto the lidar; heights: lidar; faces: campus videos and Commons photographs, looked at in the browser only.
from kit import *

def lin(h, k=.85):
    """The colour read from a picture (#rrggbb) as the material's own colour."""
    return tuple(round(k * (((int(h[i:i + 2], 16) / 255) + .055) / 1.055) ** 2.4, 4) for i in (1, 3, 5))
def turn(b, cx, cz, prof, mat, a0=0., a1=360., n=72, smooth=False, per=0, ao=None, uk=None):
    """A turned surface with n steps, prof [(radius, y)...] from the foot up; smooth: rounded along the profile too; per: u counts per full turn (seams that run to the top)."""
    L = [math.hypot(q[0] - p[0], q[1] - p[1]) or 1e-6 for p, q in zip(prof, prof[1:])]; S = [((q[1] - p[1]) / l, (p[0] - q[0]) / l) for p, q, l in zip(prof, prof[1:], L)]; run = [0.]
    for l in L: run.append(run[-1] + l)
    V = [S[0]] + [((p[0] + q[0]), (p[1] + q[1])) for p, q in zip(S, S[1:])] + [S[-1]]; V = [(p / (math.hypot(p, q) or 1), q / (math.hypot(p, q) or 1)) for p, q in V]
    P = lambda t, r, y: (cx + math.cos(t) * r, y, cz + math.sin(t) * r); N = lambda t, m: (math.cos(t) * m[0], m[1], math.sin(t) * m[0])
    for k in range(n):
        A, C = [math.radians(a0 + (a1 - a0) * (k + i) / n) for i in (0, 1)]
        for i in range(len(prof) - 1):
            (r0, y0), (r1, y1) = prof[i], prof[i + 1]; m0, m1 = (V[i], V[i + 1]) if smooth else (S[i], S[i]); R = per / 2 / math.pi if per else max(r0, r1); u0, u1 = R * A, R * C; q = ao[i] if ao else None
            if r1 < .01: b.fan([P(C, r0, y0), P(A, r0, y0), P((A + C) / 2, 0, y1)], [(0, 1, 2)], None, mat, None, [(-u1, run[i]), (-u0, run[i]), (-(u0 + u1) / 2, run[i + 1])], q, [N(C, m0), N(A, m0), (0, 1, 0)])
            else: b.fan([P(C, r0, y0), P(A, r0, y0), P(A, r1, y1), P(C, r1, y1)], [(0, 1, 2), (0, 2, 3)], None, mat, None, [(-u1, run[i]), (-u0, run[i]), (-u0, run[i + 1]), (-u1, run[i + 1])], q, [N(C, m0), N(A, m0), N(A, m1), N(C, m1)])

# ---- Jon M. Huntsman Center. Campus drone tour (CampusMania), 6:29: the west side whole; university walking tour (VeeTravels), 2:32:07 to 2:32:15: the north entrance;
#      "Huntsman Center.jpeg" (Tricia Simpson), "Uofu huntsmancenter.jpg" (Klubbit) on Commons: the ribs, the glass and the edge of the roof close.
#      The building repeats itself every quarter turn (lidar): four entrances, 48 ribs in pairs 5 and 10 degrees apart. Unseen, therefore plain: the brick wall of the low ring from the south entrance over the east side to the north entrance.
mat('hcdome', lin('#96978f', .9), .5, 'metal', 5., course=60., block=1., joint=.05, js=.45, metal=.25, grime=.25); mat('hccap', lin('#c4c4bc'), .4, 'metal', 4., metal=.4, grime=.1); mat('hcgutter', lin('#8d949a', .9), .5, 'metal', 3., metal=.4, grime=.2)
mat('hcconc', lin('#cdc7b6', .92), .85, 'concrete', 3.5, grime=.35); mat('hcrib', lin('#c9c2b0', .9), .85, 'concrete', 3., grime=.4); mat('hcbrick', lin('#a67b69', .82), .9, 'brick', 1.7, grime=.25); mat('hccoping', lin('#4a3634', .9), .5, 'metal', 3., grime=.1)
mat('hcroof', lin('#d6d0c4', .85), .9, 'roof', 4., grime=.3); mat('hcdark', (.02, .021, .023), .5, 'none', 9.); mat('hcletter', lin('#d9d8d2'), .4, 'none', 9., grime=.1); mat('hcblack', (.03, .03, .032), .5, 'none', 9.)
def huntsman(b):
    b.m = 'hcconc'; b.small = .5; cx, cz = 2634.5, 237.9; b.floodf = lambda x, y, z, n: .16 if y > 8 and n[1] > .2 else .05
    P = lambda a, r: (cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))); far = b.lod
    G = dict(frame=(.60, .60, .57), glass=(.27, .32, .38), mirror=.34, fw=.06, room=0, lit=.55, cool=.1, blinds=0.)
    # the roof, radii and heights of the lidar; the seams run up from every glazing bar
    D = [(53.2, 9.62), (52., 10.42), (50., 11.84), (48., 13.20), (44., 15.66), (40., 17.85), (36., 19.78), (32., 21.43), (28., 22.86), (24., 24.04), (20., 25.03), (16., 25.78), (12., 26.35), (6.4, 26.85)]
    if far: turn(b, cx, cz, [D[k] for k in (0, 3, 5, 7, 9, 11, 13)], 'hcdome', n=28, smooth=True, per=216); turn(b, cx, cz, [(7.25, 26.85), (7.25, 27.52), (1.7, 28.7), (1.7, 30.5), (0, 30.55)], 'hccap', n=8)
    else:
        turn(b, cx, cz, D[:9], 'hcdome', n=96, smooth=True, per=216); turn(b, cx, cz, D[8:12], 'hcdome', n=48, smooth=True, per=108); turn(b, cx, cz, D[11:], 'hcdome', n=48, smooth=True, per=54)
        turn(b, cx, cz, [(6.4, 26.8), (7.25, 27.35), (7.25, 27.55)], 'hccap', n=36, ao=[.5, None]); turn(b, cx, cz, [(7.25, 27.55), (5., 27.86), (4., 28.0), (3., 28.25), (2.5, 28.5), (2.05, 29.1), (1.65, 30.0)], 'hccap', n=36, smooth=True); turn(b, cx, cz, [(1.65, 30.), (1.95, 30.15), (1.95, 30.4), (0, 30.58)], 'hccap', n=24)
    # its edge: gutter, sloping concrete slabs with a lip, the soffit and two ring beams
    turn(b, cx, cz, [(54.4, 9.42), (53.9, 9.36), (53.2, 9.62)], 'hcgutter', n=32 if far else 96)
    if far: turn(b, cx, cz, [(52.4, 7.22), (56., 8.02), (56., 8.45), (54.4, 9.42)], 'hcconc', n=32, ao=[.5, None, None])
    else: turn(b, cx, cz, [(52.4, 7.22), (53.4, 7.22), (53.4, 7.5), (54.1, 7.5), (54.1, 7.78), (56., 8.02), (56., 8.45), (54.4, 9.42)], 'hcconc', n=96, ao=[.45, .6, .5, .6, .55, None, None])
    # glass between the ribs: 6 bars over 10 degrees, 3 over 5; the ribs run out from the posts under the slabs and over them
    for k in range(24):
        for a, d, n in ((8.5 + 15 * k, 5., 3), (13.5 + 15 * k, 10., 6)):
            w = b.wall(P(a, 52.9), P(a + d, 52.9)); h = .32; w.face(h, w.L - h, 2.6, 7.24, 0, 'hcletter', Pat((w.L - 2 * h) / n, 4.64, .035, None, .05, None, .06, 0, 1, 1, **G), n, 1)
            w = b.radial(*P(a, 52.9), math.cos(math.radians(a)), math.sin(math.radians(a)), 1.); w.face(.68, 1.32, 2.6, 7.3, .1, 'hcrib')
            if far: continue
            for u, e in ((.68, -1), (1.32, 1)): w.quad([(u, 2.6, -.2), (u, 2.6, .1), (u, 7.3, .1), (u, 7.3, -.2)], w.N(e, 0, 0), 'hcrib')
            w.prism(1., .52, [(-.1, 6.35), (.12, 6.35), (4.05, 7.88), (4.05, 8.4), (1.75, 9.72), (.35, 9.72), (.35, 9.2), (-.1, 9.0)], 'hcrib')
    # the four entrances and the low ring between them; a: the angle at which each entrance begins
    for q, a in enumerate((0., 90., 180., 270.)):
        e = a + 22.; z = a + 90.; N = 3 if far else 9; R = [a + 22. * i / N for i in range(N + 1)]; O = [P(t, 59.05) for t in R]; b.top(O + [P(t, 52.8) for t in (R[::-1] if not far else (R[-1], R[0]))], 2.75, 'hcroof')
        b.top([P(t, 59.05) for t in R] + [P(t, 57.) for t in R[::-1]], 2.4, 'hcconc', down=True, ao=.6) if not far else 0
        for i in range(N):
            w = b.wall(O[i], O[i + 1]); w.face(0, w.L, 2.4, 2.78, 0, 'hccoping')
            w = b.wall(P(R[i], 57.7), P(R[i + 1], 57.7)); n = max(1, round(w.L / .93)); w.face(0, w.L, 0, 2.4, 0, 'hcletter', Pat(w.L / n, 2.4, .05, None, .12, None, .05, 0, 1, 1, frame=(.42, .42, .40), glass=(.24, .25, .26), mirror=.12, fw=.07, room=3, lit=1., cool=.1, blinds=0.), n, 1)
        N = 6 if far else 27; R = [e + 68. * i / N for i in range(N + 1)]; O = [P(t, 64.45) for t in R]; b.top(O + [P(t, 52.8) for t in (R[::-1] if not far else R[::-2])], 3.63, 'hcroof'); west = q == 2
        def side(w, front, first=False, last=False):
            """Brick below, a deep concrete band above, a dark coping; the west quarter has a run of windows between hedge and band."""
            L = w.L; w.face(0, L, 2.38, 3.64, 0, 'hcconc'); w.box(0, L, 3.62, 3.73, -.3, .05, 'hccoping', always=not far); w.box(0, L, 2.24, 2.38, -.3, -.12, 'hcconc') if front else 0
            if west and front: w.face(0, L, 0, .55, -.25, 'hcbrick'); n = max(1, round(L / 1.03)); w.face(0, L, .55, 2.38, -.25, 'hcblack', Pat(L / n, 1.83, .02, None, .05, None, .06, 0, 1, 1, frame=(.30, .30, .29), glass=(.16, .18, .20), mirror=.2, fw=.045, room=0, lit=.6, cool=.2, blinds=.1), n, 1)
            else: w.face(0, L, 0, 2.38, -.25 if front else 0, 'hcbrick')
        for i in range(N):
            w = b.wall(O[i], O[i + 1]); side(w, True)
            if not far: w.quad([(0, 2.38, -.25), (w.L, 2.38, -.25), (w.L, 2.38, 0), (0, 2.38, 0)], (0, -1, 0), 'hcconc', None, None, .5)
        for t, s in ((e, 1), (z, -1)):                                          # the two cheeks beside each entrance
            w = b.wall(P(t, 57.), P(t, 64.45)) if s > 0 else b.wall(P(t, 64.45), P(t, 57.)); side(w, False)
            w = b.wall(P(t, 52.9), P(t, 57.)) if s > 0 else b.wall(P(t, 57.), P(t, 52.9)); w.face(0, w.L, 2.4, 3.64, 0, 'hcconc')
        if q >= 2 and not far:                                                  # the great letters stand on the edge of the roof over the doors, west and north
            T = 'JON M. HUNTSMAN CENTER'; W = [.55 if c in '. ' else .82 for c in T]; x = -sum(W) / 2 * .92
            for c, k in zip(T, W):
                x += k * .46; t = a + 11. - math.degrees(x / 59.15); v = b.radial(*P(t, 59.15), math.cos(math.radians(t)), math.sin(math.radians(t)), .5)
                if c != ' ': v.text(c, .5, 2.6, .56, .0, .10, 'hcletter')
                x += k * .46
    if not far:
        w = b.wall(P(270., 64.45), P(270., 57.)); w.text('JON M. HUNTSMAN CENTER', 2.95, 2.88, .15, .01, .04, 'hcblack', 'DejaVu Sans')      # at the north entrance, with the sign of the dome
        for r in (.62, .5, .38, .26): c = [(5.55 + r * math.cos(math.radians(t)), 2.86 + .62 * r * math.sin(math.radians(t))) for t in range(0, 181, 20)]; c2 = [(5.55 + (r - .06) * math.cos(math.radians(t)), 2.86 + .62 * (r - .06) * math.sin(math.radians(t))) for t in range(0, 181, 20)]; w.band(c2, c, .03, 'hcblack')
        # the ventilators on the low roof, where the lidar and the drone show them
        n0 = len(b.P)
        for a in (118, 127, 135, 141, 148, 157, 165, 33, 45, 62, 70, 212, 225, 240, 252, 301, 316, 335, 350): x, z = P(a, 60.2); b.lathe(x, z, [(.42, 3.63), (.42, 3.95), (.62, 4.0), (.55, 4.25), (0, 4.36)], 'hccap', 10)
        b.free.append((n0, len(b.P)))
LANDMARKS = [
    dict(id='huntsman_center', name='Jon M. Huntsman Center', at=(2634., 238.), ground=1463.42, fn=huntsman, flood=(1., .90, .76), refs=[(2566, 238, 1463.4), (2634, 305, 1463.4), (2700, 238, 1463.45)], skip=[33633100, 1319349564, *range(1421051607, 1421051616)], outline=[(2634.5 + 64.4 * math.cos(k * math.pi / 16), 237.9 + 64.4 * math.sin(k * math.pi / 16)) for k in range(32)]),
]

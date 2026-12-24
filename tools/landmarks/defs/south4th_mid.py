# 400 South from 200 East to 500 East, both sides, and the sign of Trolley Square at the corner of 700 East and 500 South.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar. Faces: docs/observed_shops.md section 6 and its films, watched in the player only, nothing kept:
#   north side i9aaVb5cjjA 2867-3029 s (Planes and Trains, September 2026, sun), south side IsA4qHy9Gss 3573-3598 s (Mr Lang, December 2026), the sign KdmJR_MbSto 1544-1579 s (September 2025) with the lidar's trace of it.
# Sizes of openings and signs are read from the films against the lidar's widths and heights. A face no film shows is a plain wall.
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import wn, units, lim, ell, arcs, clawn, G, osm, Home
from defs.south4th_east import S, E, Wd, N, coping, one, wallpq, LM, DK, PL, RM
from defs.south4th_south import *          # its small paints

def hx(h, k=.55): return tuple(round(k * (int(h[i:i + 2], 16) / 255) ** 2.2, 4) for i in (1, 3, 5))
def dull(c, a=.3): g = .3 * c[0] + .6 * c[1] + .1 * c[2]; return tuple(round(v + (g - v) * a, 4) for v in c)       # walls: the films' colours are stronger than the paint
def bk(name, h, a, k=.48, **q): mat(name, dull(hx(h, k)), .88, 'brick', 2., **{**dict(course=.07, block=.21, joint=.011, js=.12, grime=.25, alt=dull(hx(a, k)), var=.3), **q})
def pl(name, h, k=.55, **q): mat(name, dull(hx(h, k), .2), .85, 'plaster', 2.8, **{**dict(grime=.3), **q})
def Win(w, h, ww, wh, sill, px=2, py=1, d=.1, **st): return Pat(w, h, (w - ww) / 2, (w + ww) / 2, sill, sill + wh, d, 0, px, py, **{**PL, **st})
def faces(b, P, y0, y1, m, seen=(), o=0.):
    for q in b.walls(P): q.face(0, q.L, y0, y1, o, m)
def balc(q, a, c, y, d, slab='s6slab', rail='s4blk', t=.22, o=0.):
    """A balcony: slab and rail."""
    if q.s.lod: return q.face(a, c, y - t, y, o + d, slab)
    q.box(a, c, y - t, y, o, o + d, slab, always=True); bars(q, [(a + .04, o), (a + .04, o + d - .05), (c - .04, o + d - .05), (c - .04, o)], y, 1.05, rail, .42, .02)
def down(q, t, u, v, h, o0, o1, m, font='Arial', weight='bold'):
    """Letters that read downwards."""
    if q.s.lod: return
    k = len(q.s.P); q.text(t, u, v, h, o0, o1, m, font, weight); P, N_ = q.s.P, q.s.N
    for i in range(k, len(P)):
        p = P[i]; a = (p[0] - q.a[0]) * q.t[0] + (p[2] - q.a[1]) * q.t[1] - u; y = p[1] - q.y0 - v; o = (p[0] - q.a[0]) * q.n[0] + (p[2] - q.a[1]) * q.n[1]; P[i] = q.p(u + y, v - a, o)
        n = N_[i]; a = n[0] * q.t[0] + n[2] * q.t[1]; o = n[0] * q.n[0] + n[2] * q.n[1]; N_[i] = (q.t[0] * n[1] + q.n[0] * o, -a, q.t[1] * n[1] + q.n[1] * o)
pl('s6slab', '#d8d8d4'); pl('s6whi', '#e6e6e2'); pl('s6crm', '#e4dac6'); pl('s6dk', '#3c3f40', .6)

# ================================================================ 217 East, the tiled shop
for n_, h_ in (('s6t0', '#a67a52'), ('s6t1', '#8a6a4c'), ('s6t2', '#a65f48'), ('s6t3', '#7d5848'), ('s6t4', '#5f4b44')): mat(n_, hx(h_), .8, 'plaster', 2.8, course=.72, block=60., joint=.02, js=.5, grime=.25)
pl('s6or', '#cf5f41', .6); pl('s6shed', '#6a7480', .5)
def tiled(q, a, c, top, o):
    for k, m in enumerate(('s6t0', 's6t0', 's6t1', 's6t2', 's6t2', 's6t3', 's6t3', 's6t4', 's6t4', 's6t4')):
        if top - .72 * (k + 1) > -.5: q.face(a, c, top - .72 * (k + 1), top - .72 * k, o, m)
def shop217(b):
    far = b.lod; X0, X1, Z0 = -1258., -1241.6, 347.9; Z = 370.6; b.top(rect(X0, Z0, X1, Z), 5.0, 'roofwhite'); s, w, e = S(b, X0, X1, Z), Wd(b, Z0, Z, X0), E(b, Z0, Z, X1)
    for q in (s, w, e, N(b, X0, X1, Z0)): q.face(0, q.L, -.3, 5.6, 0, 's6crm'); q.box(0, q.L, 5.5, 5.7, -.3, .05, 's6crm', always=True)
    # the high block of tiles before it, a tiled pier at each end
    M = rect(-1256.3, 368., -1247.5, 372.5); b.top(M, 7.1, 'roofwhite')
    for q in b.walls(M): tiled(q, 0, q.L, 7.2, 0)
    P = rect(-1242.7, 368.6, -1241.4, 371.0); b.top(P, 5.75, 's6t0'); [tiled(q, 0, q.L, 5.76, 0) for q in b.walls(P)]; tiled(w, w.L - 2.2, w.L, 5.76, .04)
    u = lambda x: x - X0
    for q, a, c in ((s, 0, 1.75), (s, u(-1247.5), u(-1242.7)), (w, w.L - 9., w.L - 2.2), (e, 1.5, 7.)): q.box(a, c, 2.5, 3.45, 0, .35, 's6or', always=True)
    one(s, u(-1247.3), u(-1244.2), .05, 2.45, .03, 's5txt', 3, 1, RM); s.face(.1, 1.7, 0, 2.5, .03, 's5hole')
    f = S(b, -1256.3, -1247.5, 372.5); f.box(2.0, 7.0, 0, 2.55, 0, .8, 's5txt', always=True, bottom=False); one(f, 2.1, 6.9, .02, 2.5, .82, 's5txt', 6, 1, {**RM, 'frame': (.5, .5, .49)}, .06)
    f.quad([(1.8, 2.5, 1.35), (7.2, 2.5, 1.35), (7.2, 3.45, 0), (1.8, 3.45, 0)], f.N(0, .8, .6), 's6shed')
    if not far: f.box(1.8, 7.2, 2.4, 2.52, 0, 1.36, 's6shed'); units(b, [(-1249., 359.5, 2., 2., 1.4), (-1250.8, 366.6, 1.6, 1.6, 1.4)], 4.6)

# ================================================================ Library Square Condo, 231 East
bk('s6lib', '#d9d5cc', '#cfcabf', .55, js=.1, var=.25); pl('s6lbr', '#6b5a4c', .5); pl('s6lga', '#4d4640', .55); pl('s6pal', '#e6e2da', .58)
def librarycondo(b):
    far = b.lod; X0, X1, Z0, Z1 = -1198.2, -1175.4, 323.3, 369.4; H = 15.6; P = rect(X0, Z0, X1, Z1); b.top(P, 15.3, 'tnroof'); s, w = S(b, X0, X1, Z1), Wd(b, Z0, Z1, X0)
    for q in b.walls(P): q.face(0, q.L, -.6, H, 0, 's6lib')
    T = rect(-1189., 365.4, -1180., 373.8)
    for q in b.walls(T): q.face(0, q.L, -.6 if q.n[1] > -.5 else 15.3, 18.75, 0, 's6lib')
    b.top(T, 18.7, 'tnroof'); t = S(b, -1189., -1180., 373.8); s.box(8.1, 9.2, -.4, H, 0, .12, 's6lbr', always=True); s.box(18.2, 19.3, -.4, H, 0, .12, 's6lbr', always=True); t.face(1.6, 7.4, 6., 13.5, .015, 's6pal')
    # the entrance in the west field, its canopy and rails
    s.face(3.6, 7.6, 0, 2.7, .02, 's5hole'); one(s, 4.6, 6.8, .05, 2.4, .04, 's5txt', 2, 1, DK); s.box(3.2, 8.0, 2.7, 3.0, 0, 1.9, 's6slab', always=True)
    # west: open galleries, four storeys
    w.face(1.2, w.L - 1.4, .4, 14.6, .02, 's6lga', Pat(5.6, 3.55, .15, 5.45, 1.15, 3.2, .9, 0, 2, 1, frame=(.05, .045, .04), glass=(.10, .11, .115), mirror=.12, lit=.45, cool=.05, blinds=.3))
    if far: return
    [w.box(1.2, w.L - 1.4, .4 + 3.55 * k, 1.5 + 3.55 * k, .02, .3, 's6lga') for k in range(4)]; bars(s, [(1.2, 1.4), (3.4, 1.4)], 0, 1., 's5txt', .4); units(b, [(-1186., 338., 5., 2., 1.6), (-1186., 354., 5., 2., 1.7), (-1186.6, 346., 3., 1.6, 2.4)], 15.3)

# ================================================================ 243 East, Alpine Court Reporting
def alpine(b):
    X0, X1, Z0, Z1 = -1175.4, -1164.4, 325., 349.4; P = rect(X0, Z0, X1, Z1); b.top(P, 6.7, 'tnroof')
    for q in b.walls(P): q.face(0, q.L, -.5, 7., 0, 's5grey')
    S(b, X0, X1, Z1).face(.3, 10.7, .2, 6.6, .03, 's5grey', Pat(1.73, 3.2, .05, 1.68, .06, 3.14, .08, 0, 1, 2, **{**DK, 'frame': (.2, .205, .21)}))

# ================================================================ Stoneground, 249 East, with the billboard on its roof
pl('s6sg', '#4a4e4e', .5); bk('s6sgb', '#3c3f40', '#33393a', .5, js=.2); mat('s6rust', hx('#a14a34', .6), .7, 'metal', 2., grime=.2); mat('s6gb', (.24, .29, .27), .35, 'none', 2., course=.2, block=.2, joint=.02, js=.45, grime=.2); mat('s6bill', (.50, .50, .51), .6, 'none', 2., grime=.1)
def stoneground(b):
    far = b.lod; X0, X1, Z0, Z1 = -1160.2, -1147.2, 347.5, 373.9; b.top(rect(X0, Z0, X1, 365.), 7.6, 'roofwhite'); b.top(rect(X0, 365., X1, Z1), 6.9, 'roofwhite'); s, w, e = S(b, X0, X1, Z1), Wd(b, Z0, Z1, X0), E(b, Z0, Z1, X1); a = Z1 - 365.
    for q, m in ((w, 's6sgb'), (e, 's6sgb')): c = q.L - a; q.face(0 if q is w else a, c if q is w else q.L, -.4, 8., 0, m); q.face(c if q is w else 0, q.L if q is w else a, -.4, 7.2, 0, m)
    N(b, X0, X1, Z0).face(0, 13., -.4, 8., 0, 's6sgb'); s.face(0, 13., -.4, 7.2, 0, 's6sg'); S(b, X0, X1, 365.).face(0, 13., 6.9, 8., 0, 's6sgb')
    # front: glass on both floors, the name at the edge; name again round the corner
    GS = {**RM, 'frame': (.11, .12, .125)}; one(s, .9, 10.6, 3.75, 6.05, .03, 's6sg', 8, 1, GS); one(s, .9, 10.6, .05, 3.1, .03, 's6sg', 7, 2, GS)
    if far: s.face(1.6, 10.6, 6.35, 6.95, .03, 's6rust')
    else: s.text('STONEGROUND', 6.1, 6.32, .72, .1, .22, 's6rust', 'DejaVu Serif', 'bold'); down(e, 'STONEGROUND', .75, 4.6, .42, .06, .14, 's6rust', 'DejaVu Serif')
    # east: kitchen board, glass blocks, dark roller door
    e.box(1.7, 6.5, 5.5, 6.9, 0, .1, 's5txt', always=True); e.face(1.8, 6.4, 5.6, 6.8, .115, 's4blk'); e.face(1.8, 6.4, .8, 5.1, .02, 's6gb'); e.face(3.7, 6.4, .8, 4.2, .035, 's4blk')
    if not far: e.text('KITCHEN', 4.1, 5.85, .74, .115, .15, 's5txt', 'Arial', 'bold')
    # billboard: the lidar's slanting line over the front
    A, B_ = (-1157.4, 373.4), (-1146.4, 364.6); q = wallpq(b, A, B_, (-1156., 365.)); L = q.L; at = len(b.P); q.box(0, L, 11.2, 15.5, -.35, 0, 's6bill', always=True); q.box(-.05, L + .05, 11.0, 11.2, -.45, .5, 's4blk', always=True)
    b.free.append((at, len(b.P)))
    for u in (1.2, 5.2, 9.2, 12.8): p = q.p(u, 0, -.2); b.box(p[0], 7.0, p[2], .28, 4.1, .28, 's4blk')
    if not far: units(b, [(-1150.6, 352., 1.8, 2., 1.2), (-1151., 360.6, 2., 4.4, 1.3)], 7.6)

# ================================================================ Charlie Chow's Dragon Grill, 255 East
bk('s6chr', '#8e3d33', '#80352c'); pl('s6chb', '#6a4a3e', .5); mat('s6pink', hx('#e79ab0', .62), .55, 'none', 2.); mat('s6cor', hx('#ef8a4e', .62), .55, 'none', 2.); mat('s6hed', (.020, .045, .012), .95, 'plaster', 1.2, grime=.5)
def charlie(b):
    far = b.lod; X0, X1, Z0, Z1 = -1143.7, -1128.3, 348.6, 373.6; H = 3.95; b.top(rect(X0, Z0, X1, Z1), 3.35, 'tnroof'); s, w, e = S(b, X0, X1, Z1), Wd(b, Z0, Z1, X0), E(b, Z0, Z1, X1)
    for q in (w, e, N(b, X0, X1, Z0)): q.face(0, q.L, -.4, 3.6, 0, 's6chb' if q is w else 's6chr')
    # front: brick round a deep corner entrance, two shop windows
    s.face(0, 1.1, -.3, 2.7, 0, 's6chr'); s.face(5.3, 15.4, -.3, 2.7, 0, 's6chr'); d = -1.7; s.face(1.1, 5.3, -.3, 2.7, d, 's6chr'); cheek(s, 1.1, -.3, 2.7, d, 0, 1, 's6chr'); cheek(s, 5.3, -.3, 2.7, d, 0, -1, 's6chr'); flat(s, 1.1, 5.3, .02, d, 0, 'tnslab')
    one(s, 2.1, 4.2, .05, 2.4, d + .03, 's4blk', 2, 1, DK); one(s, 5.5, 8.6, .5, 2.5, .03, 's4blk', 3, 1, RM); one(s, 10.7, 14.3, .5, 2.5, .03, 's4blk', 3, 1, RM)
    # the leaning white band
    o = .75; s.quad([(-.3, 2.65, o), (15.7, 2.65, o), (15.5, H, .1), (-.1, H, .1)], s.N(0, .45, .9), 's5txt'); flat(s, -.3, 15.7, 2.65, d, o, 's5txt', True, .6); flat(s, -.1, 15.5, H, -.25, .1, 's5txt'); s.quad([(-.1, 3.35, -.25), (15.5, 3.35, -.25), (15.5, H, -.25), (-.1, H, -.25)], s.N(0, 0, -1), 's5txt')
    for u, k, g in ((-.3, -.1, -1), (15.7, 15.5, 1)): b.quad([s.p(u, 2.65, 0), s.p(u, 2.65, o), s.p(k, H, .1), s.p(k, H, 0)], s.N(g, 0, 0), 's5txt')
    y = lambda v: o - (o - .1) * (v - 2.65) / (H - 2.65) + .04
    if far: s.face(1.4, 7.4, 2.95, 3.6, .7, 's6pink'); s.face(8., 13.2, 3., 3.45, .7, 's6cor'); return
    for t, u, h, m in (("Charlie Chow's", 4.4, .60, 's6pink'), ('DRAGON GRILL', 11.1, .46, 's6cor')):
        for mm, dv, oo in (('s5red' if m == 's6pink' else 's5hole', .03, 0), (m, 0, .05)): s.text(t, u + dv, 2.98 - dv, h, y(3.0) + oo, y(3.0) + oo + .04, mm, 'DejaVu Serif' if m == 's6pink' else 'Arial', 'bold')
    bars(s, [(.1, .1), (.1, 1.5), (6.3, 1.5)], 0, 1., 's4blk', .3); s.box(7.6, 12.2, -.2, 1.35, .8, 1.7, 's6hed'); units(b, [(-1139.5, 353., 2., 2., 1.), (-1137.6, 369.6, 1.4, 2., 1.2)], 3.35)

# ================================================================ Oasis Games, 275 East
pl('s6oc', '#d6cfbf', grime=.4); bk('s6ob', '#8f8274', '#82756a', .5, course=.1, block=.4); mat('s6opk', hx('#d65aa0', .6), .55, 'none', 2.)
def oasis(b):
    far = b.lod; X0, X1, Z0, Z1 = -1128.2, -1100.6, 344.3, 373.9; H = 7.5; P = rect(X0, Z0, X1, Z1); b.top(P, 7.2, 'roofwhite'); s = S(b, X0, X1, Z1); L = s.L; a, c = 5.9, 24.3
    for q in b.walls(P):
        if q.n[1] < .5: q.face(0, q.L, -.5, H, 0, 's6ob')
    s.face(0, a, -.4, H, 0, 's6ob'); s.face(c, L, -.4, H, 0, 's6ob'); s.box(c + .2, L, -.4, 6.4, 0, .5, 's6ob', always=True, bottom=False)
    s.face(a, c, 5.6, H, -.1, 's6oc'); s.box(a, c, 2.65, 4.45, -.9, -.1, 's6oc', always=True); s.face(a, c, 4.45, 5.6, -.9, 's4blk', Pat(3.05, 1.15, .04, 3.01, .04, 1.11, .05, 0, 2, 1, **DK)); flat(s, a, c, 5.6, -.9, -.1, 's6oc', True, .6)
    d = -1.7; s.face(a, c, -.3, 2.65, d, 's4blk', Pat(3.05, 2.95, .05, 3., .35, 2.8, .06, 0, 1, 1, **RM)); flat(s, a, c, 2.65, d, -.1, 's6oc', True, .6); flat(s, a, c, .02, d, 0, 'tnslab')
    for u, g, y0, y1, o0 in ((a, 1, -.3, 2.65, d), (c, -1, -.3, 2.65, d), (a, 1, 4.45, 5.6, -.9), (c, -1, 4.45, 5.6, -.9)): cheek(s, u, y0, y1, o0, 0, g, 's6ob')
    for u in (8.6, 15.3):
        if far: s.face(u - 1.3, u + 1.3, .9, 2.4, d + .03, 's6opk'); continue
        s.text('OASIS', u, 1.25, .85, d + .02, d + .06, 's6opk', 'DejaVu Sans', 'bold'); s.text('GAMES', u + .5, .7, .38, d + .02, d + .05, 's5txt', 'Arial', 'black')
    if far: return
    one(s, 19.6, 22.2, .05, 2.4, d + .04, 's4blk', 3, 1, DK); [s.box(8. + .44 * k, 8.22 + .44 * k, -.1, .2, .3, .5, 's6opk' if k % 2 else 's5txt') for k in range(20)]; units(b, [(-1125., 354., 2., 2., 1.2), (-1114.6, 353., 2., 2.4, 1.), (-1109.4, 353.4, 2., 2., 1.2), (-1105., 362.6, 2., 3., 1.)], 7.2)

# ================================================================ Church & State, 370 South 300 East
bk('s6cs', '#9d4a3c', '#8c4034'); mat('s6csl', hx('#575b60', .5), .9, 'slate', 2., course=.18, block=.3, joint=.012, js=.35, grime=.3); mat('s6yel', hx('#f2c81c', .65), .6, 'none', 2., grime=.1)
LG = dict(frame=(.03, .031, .034), glass=(.055, .075, .115), mirror=.2, lit=.8, cool=.05, blinds=0.)
def churchstate(b):
    far = b.lod; X0, X1 = -1099.9, -1074.3; Z0, ZR, Z1 = 356.9, 364.4, 371.5; ev, rd = 7.35, 10.1
    # low gable, ridge west to east
    for z, n_ in ((Z1 + .4, 1), (Z0 - .4, -1)): b.quad([(X0, ev - .12, z), (X1 + .4, ev - .12, z), (X1 + .4, rd, ZR), (X0, rd, ZR)], (0, .94, .34 * n_), 's6csl')
    s, e = S(b, X0, X1, Z1), E(b, Z0, Z1, X1); s.box(0, s.L + .4, ev - .35, ev - .1, 0, .4, 's4blk', always=True)
    A = X1 - 3.6 - X0; s.face(0, A, -.5, ev, 0, 's6cs'); s.face(s.L - .75, s.L, -.5, ev, 0, 's6cs')
    for q in (e, b.side(X0, Z0, X1, Z1, 'w')): L = q.L; q.quad([(0, -.5, 0), (L, -.5, 0), (L, ev, 0), (0, ev, 0)], q.N(), 's6cs'); q.gable(0, L, ev, rd - ev, 0, 's6cs')
    b.extrude(rect(-1098.2, 339., -1076.3, Z0), -.6, 8.5, 's6cs', 'roofwhite', skip=()); b.extrude(rect(-1079., 352.3, X1, Z0 + .1), -.6, 12.8, 's6cs', 'roofwhite')
    # low side aisle with its own shed roof, slits in threes; the dark leaded strip above it; tall slits in the blank wall
    a0, a1 = X0, -1093.2; b.quad([(a0 - .15, 3.35, 373.55), (a1 + .2, 3.35, 373.55), (a1 + .2, 4.45, Z1), (a0 - .15, 4.45, Z1)], (0, .9, .4), 's6csl'); q = S(b, a0, a1, 373.2); q.face(0, q.L, -.5, 3.4, 0, 's6cs'); r = E(b, Z1, 373.2, a1); r.quad([(0, -.5, 0), (1.7, -.5, 0), (1.7, 4.4, 0), (0, 3.4, 0)], r.N(), 's6cs')
    one(s, .3, 6.2, 4.55, 6.65, .03, 's4blk', 9, 3, LG); [one(q, u - .16, u + .16, 1.8, 3.2, .03, 's5txt', 1, 1, LG) for u in (3., 3.6, 4.2)]; [one(s, u - .25, u + .25, y0, 7.0, .03, 's4blk', 1, 4, LG) for u, y0 in ((8.8, 3.9), (14.2, 3.9), (18.6, 3.9))]
    # corner entrance: leaded glass over a black double door, up yellow steps
    d = -1.0; c0, c1 = A, s.L - .75; s.face(c0, c1, -.5, ev, d, 's6cs'); cheek(s, c0, -.5, ev, d, 0, 1, 's6cs'); cheek(s, c1, -.5, ev, d, 0, -1, 's6cs'); one(s, c0 + .15, c1 - .15, 3.35, 6.9, d + .03, 's4blk', 5, 5, {**LG, 'frame': (.045, .046, .05), 'glass': (.20, .23, .25)}, .05); s.face(c0 + .15, c1 - .15, 1.45, 3.3, d + .03, 's4blk')
    one(e, 3.2, 6.2, 1.6, 6.9, .03, 's4blk', 5, 7, {**LG, 'frame': (.32, .32, .31), 'glass': (.08, .09, .11)}, .05)
    s.box(c0 - .5, c1 + .7, -.5, 1.45, 0, 1.2, 's6yel', always=True, bottom=False); flat(s, c0, c1, 1.45, d, 0, 's6yel')
    if far: return
    [s.box(c0 - .5, c1 + .7, -.5, 1.45 - .18 * k, 1.2 + .3 * (k - 1), 1.2 + .3 * k, 's6yel', bottom=False) for k in range(1, 8)]
    for u in (c0 - .45, c1 + .65): b.bar(s.p(u, 2.4, 0), s.p(u, 2.4, 1.2), .03, 's4blk'); b.bar(s.p(u, 2.4, 1.2), s.p(u, 1.1, 3.3), .03, 's4blk'); [b.bar(s.p(u, y, o), s.p(u, y + 1., o), .025, 's4blk') for y, o in ((1.45, 1.2), (.1, 3.3))]
    s.box(c0 - .7, c0 - .15, 2.6, 5.7, 0, .12, 's4blk'); down(s, 'COFFEE', c0 - .57, 4.35, .42, .12, .15, 's5txt', 'Arial', 'black'); s.text('TAVERN', c0 - .42, 2.72, .13, .12, .14, 's5txt', 'Arial', 'bold')
    for q, u in ((s, c0 - 2.4), (e, 1.3)): q.box(u - .95, u + .95, 2.1, 3.0, 0, .08, 's4blk'); q.text('CHURCH & STATE', u, 2.6, .19, .08, .1, 's5txt', 'Arial', 'bold'); q.text('MARKETPLACE', u, 2.27, .15, .08, .1, 's5txt', 'Arial', 'bold')
    b.lathe(s.p(c1 + .38, 0, .16)[0], s.p(c1 + .38, 0, .16)[2], [(.09, 2.7), (.09, 3.4)], 's5txt', 6)

# ================================================================ 7-Eleven, 309 East: canopy, shop, price sign
mat('s6o7', hx('#f07f2a', .62), .55, 'none', 2.); mat('s6g7', hx('#1f7a4a', .6), .55, 'none', 2.); mat('s6r7', hx('#d8262c', .6), .55, 'none', 2.); pl('s6tan', '#c4ac8c')
def seven(b):
    far = b.lod; x0, x1, z0, z1 = -1032.3, -1007.7, 357., 364.7; C = rect(x0, z0, x1, z1); at = len(b.P); b.top(C, 4.9, 'roofwhite'); b.top(C, 3.95, 's5txt', down=True, ao=.7)
    for q in b.walls(C):
        q.face(0, q.L, 3.95, 4.95, 0, 's5txt')
        for m, y in (('s6o7', 4.62), ('s6g7', 4.42), ('s6r7', 4.22)): q.face(0 if q.n[1] < .5 else 1.5, q.L, y - .13, y, .012, m)
    b.free.append((at, len(b.P)))
    for x in (-1028.6, -1024.4, -1020., -1015.6, -1011.4): b.box(x, -1.2, 360.8, .3, 5.2, .3, 's4blk')
    X0, X1, Z0, Z1 = -1015.8, -998.2, 323.6, 340.2; R = rect(X0, Z0, X1, Z1); b.top(R, 5.0, 'roofwhite'); [q.face(0, q.L, 0, 5.4, 0, 's6tan') for q in b.walls(R)]; s = S(b, X0, X1, Z1); one(s, 3.2, 12.4, .85, 3.7, .03, 's4blk', 6, 1, RM); s.box(2.8, 12.8, 3.75, 4.35, 0, 1.6, 's6slab', always=True)
    # price sign at the corner of 300 East
    x, z = -1033., 367.6; [b.box(x, -1.2, z + d, .22, 4.2, .22, 's4blk') for d in (-1.2, 1.2)]
    for y0, y1, m in ((6.1, 8.6, 's6g7'), (4.5, 6.0, 's4blk'), (2.6, 4.4, 's4blk')): b.box(x, y0, z, .5, y1 - y0, 2.8, m, bottom=y0 < 3)
    for q in (E(b, z - 1.4, z + 1.4, x + .25), Wd(b, z - 1.4, z + 1.4, x - .25)):
        q.face(.12, 2.68, 6.22, 8.48, .012, 's5txt'); q.face(.1, 2.7, 4.6, 5.9, .012, 's5txt'); [q.face(.1, 2.7, y, y + .75, .012, 's6r7') for y in (2.7, 3.55)]
        if far: q.face(.7, 2.1, 6.5, 8.2, .02, 's6r7'); continue
        q.poly([(.75, 8.25), (.75, 7.75), (1.65, 7.75), (1.1, 6.45), (1.65, 6.45), (2.15, 7.7), (2.15, 8.25)][::-1], .02, 's6r7'); q.text('ELEVEN', 1.4, 7.1, .36, .03, .05, 's6g7', 'Arial', 'black')
    if not far: [b.box(k, -.6, 360.8, .9, 2.0, .6, 's4blk') for k in (-1026.5, -1017.8, -1013.5)]; q = S(b, x0, x1, z1); q.text('7', .8, 4.12, .72, .0, .03, 's6r7', 'Arial', 'black'); units(b, [(-1008., 328.4, 2.2, 2.2, 1.7), (-1007.4, 334.2, 1.8, 1.8, 1.7)], 5.0)

# ================================================================ Block 44, 380 South 400 East
bk('s6bb', '#6d564c', '#5e4a41', .5, course=.07, block=.4); mat('s6bs', hx('#e0d3b8', .55), .85, 'stone', 2., course=.6, block=1.2, joint=.012, js=.25, grime=.3); mat('s6bt', hx('#b79a75', .5), .88, 'stone', 2., course=.16, block=.5, joint=.012, js=.4, grime=.3, alt=hx('#9c8262', .5), var=.5); pl('s6bw', '#e2e2dc'); mat('s6bl', hx('#8fc3cc', .6), .5, 'none', 2.)
TQ = dict(frame=(.50, .51, .50), glass=(.26, .44, .43), mirror=.2, lit=.35, cool=.2, blinds=.35); FH = 3.16
def bays(q, a, sp, y0, n, top, m='s6bb', w='s6bw', st=TQ, fh=FH):
    """A wall of upright strips: (kind, from, to) in metres after a; 3: wide window, 2: pair, 1: slim one, t: slim in stone. Each strip is one patterned piece."""
    for k, c, d in sp:
        W = d - c; ww = W - (.5 if k in (2, 3) else .1 if k == 1 else 1.7); q.face(a + c, a + d, y0, y0 + n * fh, .03, 's6bt' if k == 't' else w, Win(W, fh, ww, 2.0 if k in (2, 3) else 1.5, .75, 3 if k == 3 else 2 if k == 2 else 1, 1, **st), 1, n)
        if k != 't' and top > y0 + n * fh: q.face(a + c, a + d, y0 + n * fh, top, .03, w)
def shopglass(q, a, c, y0, y1, step=3.7, st=TQ): q.face(a, c, y0, y1, .035, 's6bs', Pat(step, y1 - y0, .45, step - .45, .5, y1 - y0 - .55, .15, 0, 2, 1, **{**st, 'blinds': .1, 'lit': .6}))
def block44(b):
    far = b.lod; Y = 5.4; H = 21.7; P = osm(1509142149)[0]; b.top(P, H - .3, 'roofwhite')
    BS = ((3, .7, 4.1), (1, 5.4, 5.95), (2, 7.8, 10.2), ('t', 11.8, 14.5), (2, 15.9, 18.1), (1, 19.9, 20.5), (3, 22.4, 25.8)); wings = ((-957., -938., 370.5, ((3, 1.8, 5.2), (1, 6.4, 7.0), (2, 9.1, 11.4), (1, 17., 17.6))), (-927.4, -900.8, 369.1, BS), (-893.9, -868.2, 369.2, BS), (-855., -834., 369.6, ((3, .7, 4.1), (1, 5.8, 6.4), (2, 8.2, 10.4), (1, 11.4, 12.), (2, 13., 14.8))))
    for q in b.walls(P):
        if far and q.L < 1.9: continue
        z = q.p(0, 0)[2]; x = q.p(q.L / 2, 0)[0]; front = q.n[1] > .9 and z > 368; court = not front and x > -940 and z > 339 and x < -853 and not q.n[1] < -.9
        q.face(0, q.L, -2., Y, 0, 's6bs'); q.face(0, q.L, Y, H, 0, 's6bb' if front or q.n[0] > .9 and x > -836 or q.n[0] < -.9 and x < -955 else 's6bw')
        if court and q.L > 5: q.face(.6, q.L - .6, Y, Y + 5 * FH, .02, 's6bw', Win(3.6, FH, 1.7, 1.7, .8, 2, 1, **TQ), max(1, round(q.L / 3.6)), 5)
    # the street ends stand up a little, under dark slabs that jut out
    for x0, x1, z0, z1, h in ((-957., -938.1, 358.5, 370.5, 24.6), (-927.4, -900.8, 366., 369.1, 23.6), (-893.9, -868.2, 366., 369.2, 23.6), (-855., -833., 358., 369.6, 24.6)):
        R = rect(x0, z0, x1, z1); b.extrude(R, H - .3, h - .35, 's6bb', None); O = grow(R, .7) if h > 24 else grow(R, .15); b.extrude(O, h - .35, h, 's6lga', 'roofwhite'); b.top(O, h - .35, 's6lga', down=True, ao=.6)
    for x0, x1, z, sp in wings:
        q = S(b, x0, x1, z); bays(q, 0, sp, Y, 5, H + .6); shopglass(q, .5, q.L - .5, .1, 4.4); q.box(-.1, q.L + .1, 4.95, 5.4, 0, .3, 's6bs', always=True)
    # terraces between the wings: stone front, the middle one with the garage door
    for x0, x1, g in ((-938.1, -927.4, 0), (-900.8, -893.9, 1), (-868.2, -855., 0)):
        z = 367.6; b.top(rect(x0, 338., x1, z), 5., 'tnslab'); q = S(b, x0, x1, z); q.face(0, q.L, -2., 5.1, 0, 's6bs'); q.box(0, q.L, 5.0, 5.9, -.3, .12, 's6bb', always=True)
        if g: q.face(.5, q.L - .5, -.5, 3.6, .03, 's5hole'); q.face(.8, q.L - .8, -.5, 2.9, .05, 's6slab')
        else: shopglass(q, .6, q.L - .6, .1, 4.4)
    e = E(b, 331., 368.2, -832.8); es = (e, ((3, 4.4, 7.8), (1, 9.4, 10.), (2, 11.4, 13.8), (1, 15.4, 16.), (2, 17.4, 19.8), ('t', 21., 23.6), (2, 24.8, 27.), (3, 29.6, 33.))); bays(e, 0, es[1], Y, 5, H - .4); shopglass(e, 1., 35., .1, 4.4); e.box(0, e.L, 4.95, 5.4, 0, .3, 's6bs', always=True)
    w = Wd(b, 326.1, 358.4, -956.2); bays(w, 0, ((2, 2., 4.4), (1, 6., 6.6), (3, 9., 12.4), (2, 14.6, 17.), (1, 19., 19.6), (3, 22., 25.4), (2, 28., 30.4)), Y, 5, H - .4)
    # balconies at the wing corners, in the recesses of the plan
    for k in range(5):
        y = Y + FH * k
        for x0, x1, z in ((-958.4, -955.6, 370.5), (-902.2, -899.4, 369.1), (-895.3, -892.5, 369.2), (-834.8, -831.5, 368.2)): balc(S(b, x0, x1, z), 0, x1 - x0, y + .05, 1.4)
        balc(e, 0, 3.6, y + .05, 1.4)
    q = S(b, -855., -834., 369.6)
    if far: return
    for k, c in enumerate('BLOCK'): q.text(c, 17.5, 19.6 - 1.35 * k, 1.05, .08, .2, 's5txt', 'Arial', 'bold')
    for d in (0, .75): q.quad([(16.55 + d, 12.6, .2), (16.75 + d, 12.6, .2), (17.45 + d, 14., .2), (17.25 + d, 14., .2)], q.N(), 's6bl'); q.face(16.6 + d, 17.9 + d, 12.45, 12.62, .2, 's6bl'); q.face(17.3 + d, 17.47 + d, 11.9, 14., .2, 's6bl')
    q = S(b, -957., -938., 370.5); q.box(12.6, 15.9, 9.6, 20.2, 0, .06, 's6sage'); q.text('44', 14.25, 17.6, 1.7, .06, .09, 's5txt', 'Arial', 'bold'); q.text('NOW', 14.25, 12.4, 1.1, .06, .09, 's5txt', 'Arial', 'bold'); q.text('LEASING', 14.25, 11.4, .6, .06, .09, 's5txt', 'Arial', 'bold')
pl('s6sage', '#8fa39a', .5)

# ================================================================ Quattro, 385 South 400 East, and Starbucks at its foot
bk('s6qb', '#4a4849', '#403e40', .5, course=.1, block=.4); mat('s6qw', hx('#e6e9ea', .55), .8, 'plaster', 2.8, course=.2, block=60., joint=.012, js=.3, grime=.2); mat('s6qy', hx('#e3bb63', .6), .7, 'plaster', 2.8, grime=.15); pl('s6qg', '#7d8184', .5); pl('s6qd', '#3a3d42', .55)
WQ = dict(frame=(.50, .51, .51), glass=(.17, .23, .25), mirror=.24, lit=.4, cool=.2, blinds=.4); BQ = {**WQ, 'frame': (.04, .041, .044)}
def quattro(b):
    far = b.lod; H = 24.8; P = osm(1505094452)[0]; b.top(P, H - .3, 'roofwhite'); X0, X1, Z1 = -790.9, -755.7, 370.3; F = 8.7; fh = 3.1; Y = F + .1
    for q in b.walls(P):
        x, z = q.p(q.L / 2, 0)[0], q.p(q.L / 2, 0)[2]; seen = q.n[1] > .9 and z > 369 or q.n[0] > .9
        q.face(0, q.L, -1.6, F, 0, 's6qb'); q.face(0, q.L, F, H, 0, 's6qw' if q.n[1] > .9 and z > 369 else 's6qg' if x > -750 or z < 338 and q.n[1] > .9 else 's6qd')
        if q.n[1] > .9 and 336 < z < 339 and x > -757: q.face(1., q.L - 1., 1.5, H - 1.2, .02, 's6qg', Win(5., fh, 1.5, 1.3, 1., 2, 1, **WQ), 2, 7)
        if q.n[0] > .9 and x > -746: q.face(1.5, q.L - 1.5, 1.5, H - 1.2, .02, 's6qg', Win(3.7, fh, 1.5, 1.3, 1., 2, 1, **WQ), 3, 7)
    s, w = S(b, X0, X1, Z1), Wd(b, 321.3, Z1, X0); n = lambda q, u, W, sty=WQ, y=Y, k=5, m='s6qw': q.face(u - W / 2 - .15, u + W / 2 + .15, y, y + k * fh, .02, m, Win(W + .3, fh, W, 1.65, .8, 2 if W > 1.4 else 1, 1, **sty), 1, k)
    # 400 South: recesses with balconies, windows, the yellow frame
    for a, c in ((1.6, 6.5), (17.7, 21.8)):
        s.face(a, c, Y, H - .6, .012, 's4blk', Pat(c - a, fh, (c - a) / 2 - 1.1, (c - a) / 2 + 1.1, .06, 2.3, .3, 0, 2, 1, **BQ), 1, 5); [balc(s, a, c, Y + .05 + fh * k, 1.3) for k in range(5)]
    [n(s, u, W) for u, W in ((7.8, 1.2), (11., 1.9), (14.8, 1.9), (16.6, .9), (23.8, 1.9), (27.6, 1.9), (31.1, 1.9), (33.9, 1.7))]
    s.box(12.5, 13.3, 4.5, H + .7, 0, .5, 's6qy', always=True); s.box(-1.7, 13.3, 4.5, 5.25, 0, .9, 's6qy', always=True); w.box(w.L - 15., w.L + .9, 4.5, 5.25, 0, 1.7, 's6qy', always=True)
    s.face(.5, 34.6, .1, 4.1, .03, 's6qb', Pat(4.26, 4., .35, 3.9, .1, 3.5, .15, 0, 3, 2, **{**BQ, 'lit': .6}), 8, 1); [one(s, u - W / 2, u + W / 2, 5.8, 7.6, .03, 's6qb', px, 1, BQ if px > 2 else WQ) for u, W, px in ((4.2, 3.2, 4), (9.8, 2., 2), (14.8, .9, 1), (16.6, .9, 1), (24., 2., 2), (27.6, 2., 2), (31.1, 2., 2))]
    # 400 East: dark corner with balconies, a white field, the court, the north block under its yellow slab
    L = w.L; w.face(L - 19., L - 14., F, H, .012, 's6qw'); w.face(L - 14., L - .4, F + .1, F + .1 + 5 * fh, .02, 's6qd', Win(3.4, fh, 1.9, 1.7, .8, 2, 1, **BQ), 4, 5); n(w, L - 16.5, 1.9); w.face(1., 16., 5.2, 5.2 + 6 * fh, .02, 's6qd', Win(3.75, fh, 1.8, 1.65, .8, 2, 1, **WQ), 4, 6); w.face(L - 14., L - .4, .1, 4.1, .03, 's6qb', Pat(4.5, 4., .35, 4.1, .1, 3.5, .15, 0, 3, 2, **{**BQ, 'lit': .6}), 3, 1); one(w, L - 11., L - 5., 5.8, 7.7, .03, 's6qb', 6, 1, BQ)
    [balc(w, L - 3.6, L, Y + .05 + fh * k, 1.3) for k in range(5)]; R = rect(-790.8, 321.4, -775., 337.9); b.extrude(grow(R, .9), H + .5, H + .95, 's6qy', 'roofwhite'); b.top(grow(R, .9), H + .5, 's6qy', down=True, ao=.6); b.extrude(R, H - .4, H + .5, 's6qd', None)
    # the east side over Starbucks: dark, then white, then dark with balconies
    e = E(b, 337.2, Z1, X1); e.face(.3, e.L - .2, F, H - .2, .012, 's6qd'); e.face(13.4, 27., F, H - .1, .02, 's6qw'); e.face(3.4, 13.2, Y, Y + 5 * fh, .03, 's6qd', Win(3.27, fh, 1.8, 1.65, .8, 2, 1, **WQ), 3, 5); e.face(13.6, 26.8, Y, Y + 5 * fh, .03, 's6qw', Win(3.3, fh, 1.8, 1.65, .8, 2, 1, **WQ), 4, 5); [balc(e, 0, 3.2, Y + .05 + fh * k, 1.3) for k in range(5)]
    units(b, [(-771., 335., 5., 3., 1.2), (-766., 352., 3., 5., 1.)], H - .3)
bk('s6sb', '#a68a6c', '#8e745a', .55, block=.4, var=.45)
def starbucks(b):
    far = b.lod; X0, X1, Z0, Z1 = -751.2, -744.2, 343.6, 369.5; H = 5.9; P = rect(X0, Z0, X1, Z1); b.top(P, 5.5, 'roofwhite'); s, e = S(b, X0, X1, Z1), E(b, Z0, Z1, X1)
    for q in b.walls(P): q.face(0, q.L, -1., H - .1, 0, 's6sb'); q.box(0, q.L, H - .12, H + .03, -.25, .05, 's6slab', always=True)
    one(s, 1.1, 6.1, .15, 3.3, .03, 's4blk', 4, 2, RM); s.box(.9, 6.4, 3.3, 3.6, 0, 1.6, 's4blk', always=True); [one(e, u, u + 3.4, .15, 3.3, .03, 's4blk', 3, 2, RM) for u in (5.4, 10.4, 15.4)]; e.box(20., 25.9, -.5, 5., 0, .35, 's6lbr', always=True); [e.box(u, u + 3.4, 3.3, 3.5, 0, .9, 's4blk', always=True) for u in (5.4, 10.4, 15.4)]
    s.disc(3.7, 4.55, .62, 0, .08, 's5txt', 16 if not far else 8); s.disc(3.7, 4.55, .57, 0, .1, 's6g7', 16 if not far else 8)
    s.box(.9, 6.8, -1., .1, 0, 2.6, 's6slab', always=True, bottom=False)
    if far: return
    s.poly([(3.45, 4.2), (3.95, 4.2), (4.0, 4.6), (3.88, 4.85), (3.7, 4.95), (3.52, 4.85), (3.4, 4.6)], .11, 's5txt'); s.box(4.7, 6.6, 4.75, 5.25, 0, .06, 's4blk'); s.text('DRIVE THRU', 5.55, 4.9, .2, .06, .08, 's5txt', 'Arial', 'bold'); bars(s, [(.95, 2.55), (6.75, 2.55)], .1, 1., 's4blk', .3)
    p = s.p(3.6, 0, 1.5); b.lathe(p[0], p[2], [(.03, .1), (.03, 2.5)], 's5txt', 5); b.lathe(p[0], p[2], [(1.2, 2.2), (0.01, 2.7)], 's6g7', 8, flat=True); [s.box(6.8, 7.0 + .9, -1., .1 - .25 * k, .3 + .3 * k, .6 + .3 * k, 's6slab', bottom=False) for k in range(3)]; units(b, [(-747.6, 353.4, 1.8, 3., .9)], 5.5)

# ================================================================ Beto's, 435 East, its yellow pole and the billboard at the drive
mat('s6bred', hx('#d8303a', .6), .55, 'metal', 2., course=99., block=.4, joint=.03, js=.35, grime=.15); pl('s6bwh', '#efeeea', .56); pl('s6bft', '#c22c34', .55); mat('s6col', hx('#6a3a30', .5), .6, 'metal', 2.)
def betos(b):
    far = b.lod; M = [(-723.8, 356.2), (-704.9, 356.2), (-704.9, 364.9), (-708., 364.9), (-708., 368.5), (-723.8, 368.5)]; H = 3.6; b.top(M, 3.3, 'roofwhite'); s, w = S(b, -723.8, -708., 368.5), Wd(b, 356.2, 368.5, -723.8)
    b.extrude(rect(-716.5, 348., -709.4, 356.3), -.3, 3., 's6bwh', 'roofwhite')
    for q in b.walls(M):
        L = q.L; q.face(0, L, .8, 2.5, 0, 's6bwh'); q.face(0, L, -.5, .8, .03, 's6bft'); con = 1 if q.p(0, 0)[0] == q.p(L, 0)[0] == -708. or q.p(0, 0)[2] == q.p(L, 0)[2] == 364.9 else 0
        q.quad([(-.45, 2.35, .55), (L + .45, 2.35, .55), (L, H, .05), (0, H, .05)] if not con else [(0, 2.35, .55), (L, 2.35, .55), (L, H, .05), (0, H, .05)], q.N(0, .4, .9), 's6bred'); q.quad([(0, 3.3, -.1), (L, 3.3, -.1), (L, H, .05), (0, H, .05)], q.N(0, .1, -1), 's6bred')
    b.top(grow(M, .55), 2.35, 's6bwh', down=True, ao=.6)
    for u in (2.2, 3.9, 5.6, 7.1, 11.6, 13.7): one(s, u - .65, u + .65, 1.0, 2.2, .03, 's6bwh', 1, 1, RM)
    one(s, 8.3, 9.9, .02, 2.2, .04, 's4blk', 2, 1, DK); one(w, 6., 7.4, 1.0, 2.2, .03, 's6bwh', 1, 1, RM)
    for u, W in ((1.5, 2.2), (5.6, 2.6)): s.box(u - W / 2, u + W / 2, 2.5, 3.45, 0, .62, 's5txt', always=True)
    if not far: s.text("Beto's", 1.5, 2.88, .5, .62, .65, 's6bft', 'DejaVu Serif', 'bold'); s.text('MEXICAN FOOD', 1.5, 2.58, .17, .62, .64, 's6g7', 'Arial', 'bold'); s.text('WE ARE OPEN', 5.6, 3.05, .27, .62, .64, 's6bft', 'Arial', 'bold'); s.text('DRIVE THRU', 5.6, 2.65, .27, .62, .64, 's6bft', 'Arial', 'bold'); bars(s, [(.2, 2.2), (15., 2.2)], 0, .9, 's6bft', .5)
    b.box(-705.1, -.5, 369.6, .3, 3.9, .3, 's6yel'); b.box(-705.1, 3.4, 369.6, .35, 4.3, .75, 's4blk')
    # billboard on one column over the west drive, two boards back to back
    b.lathe(-724.9, 362., [(.42, -.5), (.42, 8.2)], 's6col', 8 if not far else 5); at = len(b.P); b.box(-724.9, 8.1, 362., 4., .3, 14.8, 's6col', bottom=True)
    for x in (-726.3, -723.5): b.box(x, 8.7, 362., .3, 4.3, 14.6, 's6bill', bottom=True)
    b.free.append((at, len(b.P)))

# ================================================================ encore, 489 East
bk('s6eb', '#8b837a', '#756e67', .5, course=.1, block=.3, var=.45); mat('s6ew', hx('#eceeec', .55), .75, 'plaster', 2.8, course=1.15, block=2.1, joint=.02, js=.3, grime=.15); pl('s6eg', '#a7a6a2', .52); mat('s6es', dull(hx('#8d7a6c', .42), .4), .8, 'plaster', 2.8, course=.2, block=60., joint=.02, js=.4, grime=.2); pl('s6ed', '#4b4c50', .5)
def encore(b):
    far = b.lod; H = 22.3; F = 4.9; fh = 3.1; P = [(-685.1, 296.4), (-642.7, 296.4), (-642.7, 316.), (-665.4, 316.), (-665.4, 325.9), (-592., 325.), (-592., 367.4), (-618.6, 367.4), (-618.6, 345.1), (-659., 345.1), (-659., 367.4), (-685.1, 367.4)]; b.top(P, H - .3, 'roofwhite')
    for q in b.walls(P):
        x, z = q.p(q.L / 2, 0)[0], q.p(q.L / 2, 0)[2]; court = q.n[1] > .9 and 344 < z < 346 or z > 346 and (q.n[0] > .9 and x < -655 or q.n[0] < -.9 and x > -620); q.face(0, q.L, -2.2, F, 0, 's6eb'); q.face(0, q.L, F, H, 0, 's6whi' if court or q.n[0] < -.9 and x < -684 else 's6eg')
        if court: n = max(2, round(q.L / 5.)); q.face(.5, q.L - .5, 7.4, 7.4 + 4 * fh + 1.2, .02, 's6whi', Win(5., 3.4, 1.8, 1.7, .9, 2, 1, **WQ), n, 4)
    # podium terrace between the wings
    b.top(rect(-659., 345., -618.6, 366.9), 6.8, 'tnslab'); q = S(b, -659., -618.6, 366.9); q.face(0, q.L, -2., 5.2, 0, 's6eb'); q.box(0, q.L, 5.2, 5.6, 0, .2, 's6slab', always=True); q.face(0, q.L, 5.6, 7.7, -.02, 's6eb'); q.face(18., 40., .3, 4.4, .03, 's6eb', Pat(5.5, 4.1, .7, 4.8, .1, 3.8, .15, 0, 4, 1, **BQ), 4, 1)
    if not far: bars(q, [(0, -.1), (q.L, -.1)], 7.7, .9, 's5txt', .8)
    # south end of the east wing: brick foot, grey with balconies, brown boarding, the white corner block with the name
    s = S(b, -618.6, -592., 367.4); s.box(0, 14.6, 4.75, 5.15, 0, .25, 's6slab', always=True); s.face(.4, 5.4, .3, 4.4, .03, 's6eb', Pat(5., 4.1, .3, 4.7, .1, 3.8, .15, 0, 4, 1, **BQ), 1, 1); one(s, 6., 8.6, .1, 3., .03, 's6eb', 2, 1, DK); one(s, 10.6, 13., .9, 3.2, .03, 's5txt', 2, 1, WQ)
    s.face(6.8, 11.4, F + .3, H - .2, .015, 's4blk', Pat(4.6, 3.4, 1., 3.6, .06, 2.4, .3, 0, 3, 1, **WQ), 1, 5); [balc(s, 6.8, 11.4, F + .35 + 3.4 * k, 1.3) for k in range(5)]; s.face(1., 5.6, F + .3, F + .3 + 17., .02, 's6eg', Win(4.6, 3.4, 1.9, 1.8, .8, 2, 1, **WQ), 1, 5); s.face(11.6, 15.6, F + .3, H - .1, .02, 's6es'); s.face(15.6, 17.6, 11., H - .2, .02, 's6es', Win(2., 3.4, .5, 1.2, 1., 1, 1, **WQ), 1, 3)
    B_ = rect(-603.4, 362.4, -591.7, 367.7); b.extrude(B_, -2., 11., 's6ew', 'tnslab'); q = S(b, -603.4, -591.7, 367.7); e = E(b, 362.4, 367.7, -591.7)
    for r, us in ((q, (4.2, 8.9)), (e, (2.6,))): [one(r, u - .85, u + .85, y, y + 2.3, .03, 's6ew', 2, 1, BQ) for u in us for y in (4.5, 7.8)]
    [one(q, 1., 1.4, y, y + 1., .03, 's6ew', 1, 1, BQ) for y in (6., 9.2)]; one(q, 3.9, 7.6, .4, 2.7, .03, 's6ew', 4, 1, RM); one(q, 1.4, 2.4, .4, 2.7, .03, 's6ew', 1, 1, DK); q.box(3.5, 8.6, 3.2, 3.35, 0, 1.4, 's6slab', always=True); q.box(10.4, 11.4, 3.5, 10.6, 0, .35, 's6eg', always=True)
    s.face(18.4, 22.4, 11.2, H - .3, .02, 's6eg', Win(4., 3.4, 1.8, 1.7, .9, 2, 1, **WQ), 1, 3); [balc(s, 22.6, 26.6, 11.2 + 3.4 * k, 1.6) for k in range(3)]; s.face(22.6, 26.4, 11.2, H - .3, .02, 's4blk', Pat(3.8, 3.4, .5, 3.3, .06, 2.4, .3, 0, 3, 1, **WQ), 1, 3)
    if not far: down(q, 'encore', 10.7, 8.55, .72, .35, .4, 's5txt', 'DejaVu Sans'); q.text('489', 10.9, 3.75, .3, .35, .38, 's5txt', 'Arial', 'bold'); q.box(3., 11.2, -2., .4, 0, 2.2, 's6eb', bottom=False); bars(q, [(3.05, 2.15), (9.2, 2.15)], .4, 1., 's5txt', .6); e.text('encore', 2.65, 3.1, .5, .02, .06, 's4blk', 'DejaVu Sans', 'bold')
    # west side: two dark storeys of brick, white with windows, balconies at the corner of 400 South
    w = Wd(b, 296.4, 367.4, -685.1); L = w.L; w.face(0, L, F, 7.8, .02, 's6ed'); w.face(1., L - 11., 1.2, 1.2 + 6.4, .03, 's6ed', Win(3.75, 3.2, 1.8, 1.7, .9, 2, 1, **WQ), 15, 2); w.face(1., L - 11., 8., 8. + 4 * 3.4, .03, 's6whi', Win(3.75, 3.4, 1.8, 1.7, .9, 2, 1, **WQ), 15, 4); w.face(L - 10.4, L, 7.8, H, .02, 's6ed'); w.face(L - 9.6, L - 5.4, 8., 21.6, .03, 's6ed', Win(4.2, 3.4, 1.9, 1.7, .9, 2, 1, **WQ), 1, 4)
    v = S(b, -685.1, -659., 367.4); v.face(0, 5.4, F, H, .02, 's6ed'); v.face(6., 25.6, 5.4, 5.4 + 5 * 3.35, .02, 's6eg', Win(4.9, 3.35, 1.9, 1.8, .8, 2, 1, **WQ), 4, 5); v.face(1., 25., .3, 4.4, .03, 's6eb', Pat(6., 4.1, .9, 5.1, .1, 3.8, .15, 0, 4, 1, **BQ), 4, 1); v.box(0, 26.1, 4.75, 5.15, 0, .25, 's6slab', always=True)
    for k in range(4): y = 8.1 + 3.4 * k; balc(w, L - 4.6, L, y, 1.5, t=.35); balc(v, -1.5, 3.6, y, 1.5, t=.35); [w.face(L - 4., L - 1., y + .05, y + 2.4, .04, 's4blk')]
    units(b, [(-664., 341., 6., 4., 1.8), (-612., 340., 4., 3., 1.6)], H - .3)

# ================================================================ Avia, 330 East, with the corner restaurant
pl('s6av', '#ddd3c4'); pl('s6avb', '#5d84a0', .5); pl('s6avj', '#ddd3c4', .52, course=3.1, block=3.9, joint=.03, js=.55, grime=.5); mat('s6avk', dull(hx('#5d84a0', .5), .2), .55, 'none', 2.8, course=1.55, block=1.3, joint=.022, js=.5, grime=.25); mat('s6avf', dull(hx('#8f8a82', .5), .2), .88, 'concrete', 2.8, course=2.6, block=3.9, joint=.025, js=.5, grime=.6); mat('s6avl', hx('#5a4038', .5), .75, 'wood', 1.6, course=99., block=.25, joint=.05, js=.7, grime=.2); mat('s6tr', hx('#d42a34', .6), .55, 'none', 2., grime=.1)
WA = dict(frame=(.45, .46, .45), glass=(.22, .30, .32), mirror=.24, lit=.4, cool=.15, blinds=.35)
def avia(b):
    far = b.lod; H = 32.5; C = 22.3; f0 = 5.2; fh = 3.1; P = [(-1032.4, 426.), (-1030.4, 426.), (-1030.4, 418.), (-1003., 417.4), (-1003., 425.2), (-987., 425.2), (-987., 417.4), (-951., 418.), (-950.6, 474.), (-963.2, 476.), (-1001.7, 476.7), (-1001.6, 457.6), (-971., 457.6), (-969., 455.5), (-969., 435.), (-1011., 435.), (-1014.8, 435.), (-1014.9, 477.8), (-1032.4, 477.6)]
    b.top(P, H - .4, 'roofwhite'); b.top(rect(-1015., 435., -968., 477.), 9.4, 'tnroof')
    for q in b.walls(P):
        x, z = q.p(q.L / 2, 0)[0], q.p(q.L / 2, 0)[2]; court = 434 < z < 475 and -1016 < x < -968; back = q.n[1] > .8 and z > 470
        # the backs, that no film shows: the front's stuff carried round without its openings - concrete at the foot, cream boards, blue ones above
        if back or court: q.face(0, q.L, 9. if court else -1., C, 0, 's6avj'); q.face(0, q.L, C, H, 0, 's6avk')
        else: q.face(0, q.L, -1., H, 0, 's6avb')
        if back: q.box(0, q.L, -1., f0 - .4, 0, .12, 's6avf', always=True, bottom=False); q.box(0, q.L, f0 - .4, f0 - .2, 0, .2, 's6avb', always=True)
        if back or court: q.box(0, q.L, C - .12, C + .12, 0, .1, 's6avb', always=True)
        q.box(0, q.L, H, H + .5, -.3, .06 if back or court else 0, 's6avb') if not far else None
    # the court stands on the car park: its closed south side between the two wings
    G = rect(-1015., 474., -1001.5, 477.4); b.extrude(G, -1., f0 - .4, 's6avf', 'tnroof'); b.extrude(G, f0 - .4, 9.4, 's6avj', 'tnroof'); g = S(b, -1015., -1001.5, 477.4); g.box(0, g.L, 9.4, 10.4, -.25, 0, 's6avb', always=True)
    grid = lambda q, a, c, y0, n, st=WA, m='s6av', W=2.2, HH=2.0, p=3.9, d=.45: q.face(a, c, y0, y0 + n * fh, .02, m, Win(p, fh, W, HH, .55, 2, 1, d, **st), max(1, round((c - a) / p)), n)
    def cream(q, a, c, o, shop=True):
        """The cream frame of six rows of deep openings over the shop floor; its lowest rows partly closed by brown slats."""
        q.box(a, c, -1., C, 0, o, 's6av', 'roofwhite', always=True, bottom=False); n = max(1, round((c - a) / 3.9)); st = (c - a) / n; v = o + .02; q.face(a, c, f0, f0 + fh, v, 's6av', Win(st, fh, 2.1, 2.0, .55, 6, 1, .3, frame=(.075, .045, .035), glass=(.04, .03, .026), mirror=.05, lit=.1, blinds=0.), n, 1)
        q.face(a, c, f0 + fh, f0 + 5 * fh, v, 's6av', Win(st, fh, 2.1, 2.0, .55, 2, 1, .45, **WA), n, 4)
        if shop: k = max(1, round((c - a) / 7.8)); q.face(a, c, .05, 4.6, v + .01, 's6av', Pat((c - a) / k, 4.55, .5, (c - a) / k - .5, .1, 3.7, .35, 0, 4, 1, **RM), k, 1); q.box(a + .3, c - .3, 3.95, 4.15, o, o + .7, 's4blk') if not far else None
    n = N(b, -1030.4, -951., 417.4); u = lambda x: -951. - x
    cream(n, u(-1003.), u(-1021.8), .9); cream(n, .5, u(-987.), .9)
    # the blue part between, lower than the rest, its shop front black
    B_ = rect(-1003., 417.6, -987., 425.3); b.extrude(B_, -1., C - .4, 's6avb', 'tnslab', skip=()); q = N(b, -1003., -987., 417.6); grid(q, .4, 15.6, f0 + fh, 4, m='s6avb', W=1.7, HH=2.3, p=2.53, d=.1); q.face(.4, 15.6, f0, f0 + fh, .02, 's6avb', Win(3.04, fh, 1.9, 2.2, .5, 6, 1, .2, frame=(.075, .045, .035), glass=(.04, .03, .026), mirror=.05, lit=.1, blinds=0.), 5, 1); q.face(.2, 15.8, .05, 4.7, .03, 's4blk', Pat(3.9, 4.65, .1, 3.8, .1, 4.2, .15, 0, 2, 1, **RM), 4, 1)
    # blue glass storeys above
    for a, c in ((.6, u(-987.) - .4), (u(-1003.) + .4, u(-1021.8))): grid(n, a, c, C + .3, 3, m='s6avb', W=2.3, HH=2.3, p=3.0, d=.08)
    r = N(b, -1003., -987., 425.2); grid(r, .4, 15.6, C + .3, 3, m='s6avb', W=2.3, HH=2.3, p=3.0, d=.08)
    # 300 East: cream frame; the dark corner with balconies over the red-banded restaurant
    w = Wd(b, 426., 477.6, -1032.4); cream(w, 0, w.L, 1.0); grid(w, .6, w.L - .6, C + .3, 3, m='s6avb', W=2.3, HH=2.3, p=3.2, d=.08)
    D = N(b, -1030.4, -1021.8, 417.4); D.face(0, D.L, 8.6, H, .02, 's6qd', Pat(4.3, fh, .7, 3.6, .06, 2.4, .2, 0, 2, 1, **WA), 2, 7); wc = Wd(b, 418., 426., -1030.4); wc.face(0, wc.L, 8.6, H, .02, 's6qd', Pat(4., fh, .6, 3.4, .06, 2.4, .2, 0, 2, 1, **WA), 2, 7)
    for k in range(7): y = 8.65 + 3.4 * k; at = len(b.P); b.box(-1027.3, y - .25, 421., 11.6, .25, 9.6, 's6qd', bottom=True); b.free.append((at, len(b.P))); (bars(N(b, -1033.1, -1021.6, 416.2), [(0, 0), (11.5, 0)], y, 1.05, 's4blk', .5, .016), bars(Wd(b, 416.2, 426., -1033.1), [(0, 0), (9.8, 0)], y, 1.05, 's4blk', .5, .016)) if not far else None
    T = rect(-1033.6, 416.4, -1021.6, 426.4); b.extrude(T, -1., 8.6, 's6av', 'tnslab')
    for q in (N(b, -1033.6, -1021.6, 416.4), Wd(b, 416.4, 426.4, -1033.6)):
        L = q.L; q.face(.4, L - .4, .05, 3.7, .03, 's4blk', Pat(2.2, 3.65, .06, 2.14, .1, 3.5, .1, 0, 1, 2, **RM)); q.face(.4, L - .4, f0, f0 + fh, .02, 's6av', Win(3.6, fh, 2.1, 2.0, .55, 6, 1, .3, frame=(.075, .045, .035), glass=(.04, .03, .026), mirror=.05, lit=.1, blinds=0.), 3, 1); q.box(-.9 if q.n[0] > -.5 else 0, L + (.9 if q.n[0] < -.5 else 0), 3.75, 4.2, 0, .9, 's6tr', always=True)
        if far: q.face(2., 9., 4.4, 5.1, .1, 's6tr')
        else: q.text('TEPANYAKI', L / 2 - .5 if q.n[0] < -.5 else L / 2 + 1., 4.42, .8, .3, .45, 's6tr', 'Arial', 'black'); q.text('KITCHEN', (L / 2 + 3.6) if q.n[0] < -.5 else L / 2 + 5., 4.42, .38, .3, .42, 's5txt', 'Arial', 'bold') if q.n[0] > -.5 else None
    # east side: cream frames with balconies over a black corner shop
    e = E(b, 418., 474., -950.8); cream(e, 34., 56., .5, False); e.face(34., 56., .05, 4.6, .53, 's4blk', Pat(5.5, 4.55, .2, 5.3, .1, 4.1, .2, 0, 2, 1, **RM), 4, 1); units(b, [(-1022., 428., 5., 3., 1.6), (-960., 440., 3., 6., 1.4), (-1024., 460., 4., 6., 1.4)], H - .4)

# ================================================================ The Shop, 350 East
pl('s6ss', '#c9ccd0'); pl('s6sk', '#2b2c2e', .55)
def theshop(b):
    far = b.lod; X0, X1, Z0, Z1 = -938., -918.4, 416.1, 463.; y0, H = 5.6, 18.2; B_ = rect(X0 + .9, Z0 + 1.6, X1, Z1); [q.face(0, q.L, -.6, y0, 0, 's6sk') for q in b.walls(B_)]; P = rect(X0, Z0, X1, Z1); b.top(P, y0, 's6sk', down=True, ao=.5); b.top(P, H - .3, 'roofwhite'); n, w = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0)
    for q in (n, w, E(b, Z0, Z1, X1), S(b, X0, X1, Z1)): q.face(0, q.L, y0, H, 0, 's6ss')
    GS = dict(frame=(.05, .052, .056), glass=(.13, .22, .28), mirror=.3, lit=.6, cool=.6, blinds=.1); f = lambda q, a, c, y, k, nn: q.face(a, c, y, y + 3.95 * k, .02, 's6ss', Pat(1.45, 3.95, .22, 1.23, .2, 3.75, .3, 0, 1, 1, **GS), nn, k)
    f(w, .4, w.L - .4, y0 + .6, 3, 32); f(n, .4, 12.6, y0 + .6, 3, 8); f(n, 12.6, 19.2, y0 + .6 + 7.9, 1, 4); n.face(12.6, 19.2, y0 + .3, y0 + .6 + 7.7, .03, 's4blk', Pat(1.65, 3.95, .05, 1.6, .06, 3.85, .1, 0, 1, 1, **GS), 4, 2)
    if not far: [n.box(.4 + 1.525 * k - .12, .4 + 1.525 * k + .12, y0 + .5, H - .4, 0, .22, 's6ss') for k in range(9)]; [w.box(.4 + (w.L - .8) / 32 * k - .12, .4 + (w.L - .8) / 32 * k + .12, y0 + .5, H - .4, 0, .22, 's6ss') for k in range(33)]
    n.box(0, n.L, y0, y0 + .75, 0, .08, 's6sk', always=True); g = N(b, X0 + .9, X1, Z0 + 1.6); g.face(.6, g.L - .4, .1, 3.3, .03, 's6sk', Pat(1.75, 3.2, .05, 1.7, .05, 3.15, .1, 0, 1, 1, **{**RM, 'glass': (.14, .17, .18)}))
    v = Wd(b, Z0 + 1.6, Z1, X0 + .9); v.face(.6, 9., .1, 3.3, .03, 's6sk', Pat(1.7, 3.2, .05, 1.65, .05, 3.15, .1, 0, 1, 1, **RM))
    if not far: n.text('WORKSPACE  /  SHOPWORKSPACE.COM', 9.3, y0 + .18, .5, .08, .11, 's5txt', 'Arial', 'bold')
    b.extrude(rect(-934., 421.5, -924., 440.), H - .3, H + .5, 's6slab', 'roofwhite'); b.extrude(rect(-922.4, 421., -918.6, 432.), H - .3, H + 3.1, 's6ss', 'roofwhite')

# ================================================================ 376 East: the bank's long office block, its low signs
pl('s6cp', '#c9c7c2', .52); bk('s6cb', '#5d4a42', '#54423a', .5); mat('s6cg', hx('#5b6c86', .5), .5, 'none', 2.)
def chase(b):
    far = b.lod; X0, X1, Z0, Z1 = -911.6, -845.4, 420.2, 445.; H = 11.; P = rect(X0, Z0, X1, Z1); b.top(P, 10.4, 'roofwhite'); n = N(b, X0, X1, Z0)
    for q in b.walls(P): q.face(0, q.L, -.7, H, 0, 's6cb')
    U = lambda x: X1 - x; OG = dict(frame=(.05, .05, .052), glass=(.13, .17, .19), mirror=.28, lit=.5, cool=.4, blinds=.2)
    for a, c in ((0, U(-876.4)), (U(-882.), n.L)):
        for y0, y1 in ((.4, 2.9), (5.0, 6.5), (8.6, 9.8)): n.face(a, c, y0, y1, .02, 's4blk', Pat(1.6, y1 - y0, .03, 1.57, .03, y1 - y0 - .03, .06, 0, 1, 1, **OG))
        for y0, y1 in ((2.9, 5.), (6.5, 8.6), (9.8, 11.)): n.box(a, c, y0, y1, 0, .9, 's6cp', always=True)
    # brick stair tower in the middle, the dark entrance beside it
    n.box(U(-876.4), U(-882.), -.7, H + .4, 0, 1.4, 's6cb', always=True, bottom=False); n.face(U(-876.4) - 7., U(-876.4) - .4, 0, 2.8, .05, 's5hole'); b.extrude(rect(-890.4, 435.2, -869.6, 439.6), 10.4, 14., 's6cp', 'roofwhite'); b.extrude(rect(-845.4, 429.6, -841.2, 436.7), -.6, 2.2, 's6cb', 'roofwhite')
    # bank sign at the corner of 400 East, tenants' board at the west drive
    x, z = -847.6, 407.8; b.box(x, -.2, z, 3.5, 1.05, .6, 's4blk'); b.box(x, .85, z, 3.8, .95, .8, 's6slab', bottom=not far)
    for q in (N(b, x - 1.9, x + 1.9, z - .4), S(b, x - 1.9, x + 1.9, z + .4)):
        q.face(.1, 3.7, .93, 1.72, .012, 's6cg')
        if not far: q.text('CHASE', 1.55, 1.1, .46, .012, .05, 's5txt', 'Arial', 'bold'); q.band([(3.05 + .13 * math.cos(math.pi * (k + .5) / 4), 1.33 + .13 * math.sin(math.pi * (k + .5) / 4)) for k in range(8)], [(3.05 + .28 * math.cos(math.pi * (k + .5) / 4), 1.33 + .28 * math.sin(math.pi * (k + .5) / 4)) for k in range(8)], .03, 's4navy', closed=True)
    x, z = -899.5, 414.6; b.box(x, -.8, z, 2.9, 1.2, .6, 's6slab'); b.box(x, .4, z, 2.6, .95, .5, 's4blk', 's6slab')
    if not far: q = N(b, x - 1.3, x + 1.3, z - .25); [q.face(.08, 2.52, y, y + .27, .012, 's5txt') for y in (.45, .76, 1.05)]

# ================================================================ KeyBank, 410 East
bk('s6kb', '#c0a988', '#b39b7b', .52); pl('s6kf', '#cfc5b2', .52); mat('s6ks', hx('#7d6a58', .5), .92, 'plaster', 2., course=.14, block=.33, joint=.012, js=.45, grime=.35, alt=hx('#6a5a4b', .5), var=.5)
def key(q, u, y, h, o):
    """The bank's red key lying on its side."""
    q.band([(u + h * .22 * math.cos(k * math.pi / 4), y + h * .3 * math.sin(k * math.pi / 4)) for k in range(8)], [(u + h * .5 * math.cos(k * math.pi / 4), y + h * .6 * math.sin(k * math.pi / 4)) for k in range(8)], o, 's6r7', closed=True); q.face(u + h * .45, u + h * 2., y - h * .13, y + h * .13, o, 's6r7'); q.face(u + h * 1.6, u + h * 1.85, y - h * .45, y, o, 's6r7')
def keybank(b):
    far = b.lod; O = (-791.4, 414.6, -777.6, 428.9); h = Home(b, 1305.1, 1305.1, 's6kb', 's6kf', .9); I = (O[0] + .9, O[1] + .9, O[2] - .9, O[3] - .9); C = rect(*O)
    b.top(C, 3.2, 's6kf', down=True, ao=.6); [q.face(0, q.L, 3.2, 4.05, 0, 's6kf') for q in b.walls(C)]; b.frustum(C, 4.05, [((O[0] + O[2]) / 2, (O[1] + O[3]) / 2)], 6.75, 's6ks'); n, w = N(b, I[0], I[2], I[1]), Wd(b, I[1], I[3], I[0])
    for q in b.walls(rect(*I)): q.face(0, q.L, -.5, 3.2, 0, 's6kb')
    n.face(3.4, 8.2, 0, 3.0, .02, 's5hole'); one(n, 4.2, 7.4, .05, 2.6, .04, 's4blk', 3, 1, DK); at = len(b.P); D = rect(-777.6, 417.6, -768.1, 424.5); b.top(D, 3.2, 'tnroof'); b.top(D, 2.7, 's6kf', down=True, ao=.6); [q.face(0, q.L, 2.7, 3.25, 0, 's6kf') for q in b.walls(D)]; b.free.append((at, len(b.P))); [b.box(-769., -.3, z, .4, 3.1, .4, 's6kb') for z in (418.2, 423.9)]
    for q, u, k in ((N(b, O[0], O[2], O[1]), 7.4, .55), (Wd(b, O[1], O[3], O[0]), 4.2, .42)):
        if far: q.face(u - 2., u + 1.8, 3.35, 3.9, .03, 's5txt')
        else: q.text('KeyBank', u - k * 1.3, 3.38, k, .02, .12, 's5txt', 'Arial', 'bold'); key(q, u + k * 2.1, 3.62, k, .06)
    # sign on a dark post at the drive: white field with the name, red below
    x, z = -768., 416.4; b.box(x, -.3, z + 1., .45, 5.2, .45, 's4blk'); b.box(x, 4.8, z, .45, 2.1, 3., 's5txt', bottom=not far)
    for q in (E(b, z - 1.5, z + 1.5, x + .225), Wd(b, z - 1.5, z + 1.5, x - .225)):
        q.face(0, 3., 4.8, 5.25, .012, 's6r7')
        if not far: q.text('KeyBank', 1.5, 6.15, .48, .012, .03, 's4blk', 'Arial', 'bold'); key(q, 1.0, 5.72, .4, .02)

# ================================================================ 420 East and 430 East
pl('s6ft', '#d8b98f'); mat('s6fb', hx('#5b4a40', .5), .88, 'stone', 2., course=.2, block=.5, joint=.012, js=.4, grime=.3); mat('s6fr', hx('#a32a3a', .55), .75, 'none', 2., grime=.25)
def shop420(b):
    far = b.lod; P = [(-747., 418.7), (-733., 418.7), (-733., 427.), (-735.2, 427.), (-735.2, 430.8), (-733.8, 430.8), (-733.8, 436.4), (-737.1, 436.4), (-744.2, 436.4), (-744.2, 432.), (-747., 432.)]; b.top(P, 4.3, 'roofwhite'); R = rect(-744.2, 436.4, -737.1, 448.4); b.extrude(R, -.4, 3.1, 's6ft', 'roofwhite')
    for q in b.walls(P): q.face(0, q.L, -.4, 1.1, .03, 's6fb'); q.face(0, q.L, 1.1, 4.75, 0, 's6ft')
    if not far: b.parapet(P, 4.3, .45, .25, 's6ft')
    n, w = N(b, -747., -733., 418.7), Wd(b, 418.7, 432., -747.); u = lambda x: -733. - x
    # the small glass gable with its crossed red bars, red roof behind it
    a, c, m = u(-736.4), u(-744.), u(-740.2); b.tri([n.p(a, 4.2, .05), n.p(c, 4.2, .05), n.p(m, 7.1, .05)], n.N(), 's6cg'); [b.quad([n.p(k, 4.1, .35), n.p(m, 7.25, .35), n.p(m, 7.25, -2.4), n.p(k, 4.1, -2.4)], n.N(sgn * .75, .8, 0), 's6fr') for k, sgn in ((a - .3, -1), (c + .3, 1))]; b.tri([n.p(c, 4.2, -2.4), n.p(a, 4.2, -2.4), n.p(m, 7.1, -2.4)], n.N(0, 0, -1), 's6fr')
    one(n, 5.4, 9.2, 1.1, 4.1, .03, 's4blk', 4, 3, RM); one(n, 10., 13.4, 1.1, 2.7, .03, 's4blk', 3, 1, RM); one(w, .6, 3.4, 1.1, 2.7, .03, 's4blk', 3, 1, RM)
    for q, s0, s1, y in ((n, 9.8, 14.2, 2.75), (w, -.2, 3.8, 2.75), (w, 9.6, 12.8, 2.75), (Wd(b, 436.4, 448.4, -744.2), 1.2, 4.4, 2.2)): clawn(q, s0, s1, y - .1, y + .75, .95, 's6fr')
    if far: return
    for p, r in (((a, 4.25), (m, 7.1)), ((c, 4.25), (m, 7.1)), ((a, 4.25), ((c + m) / 2, 5.7)), ((c, 4.25), ((a + m) / 2, 5.7))): b.bar(n.p(p[0], p[1], .12), n.p(r[0], r[1], .12), .05, 's6crm' if r[1] > 7 else 's6fr')
    units(b, [(-742.4, 425.6, 1.8, 2., 1.4), (-738.4, 425.4, 1.6, 2., 1.5), (-740.4, 434.6, 4., 2., 1.3)], 4.3)
pl('s6yw', '#e4d08a'); pl('s6grn', '#1f4f3a', .55); mat('s6lf', hx('#8fae4c', .55), .8, 'plaster', 2.8)
def coffee(b):
    far = b.lod; X0, X1, Z0, Z1 = -721.9, -707.1, 417., 445.5; H = 3.95; P = rect(X0, Z0, X1, Z1); b.top(P, 3.45, 'roofwhite'); n, w = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0)
    for q in b.walls(P): q.face(0, q.L, -.4, H, 0, 's6yw')
    n.face(.3, 14.5, .9, 2.7, .03, 's4blk', Pat(2.03, 1.8, .05, 1.98, .05, 1.75, .08, 0, 1, 1, **RM), 7, 1); n.face(0, n.L, -.4, .9, .02, 's6lbr'); one(n, 9.6, 10.9, .02, 2.5, .05, 's6lbr', 1, 1, DK)
    clawn(n, -.3, n.L + .3, 2.55, 3.7, 1.3, 's6grn'); clawn(w, -.3, 9.4, 2.55, 3.7, 1.0, 's6grn'); w.poly([(14.6, .1), (17.2, .1), (18.8, 1.0), (17.4, 1.2), (16.6, 2.9), (15.9, 1.6)], .02, 's6lf')
    q = N(b, X0, X1, Z0 - 3.2); q.box(0, 12.6, -.5, .95, -.25, 0, 's6slab', always=True)
    if not far: n.face(6.6, 9.4, 2.3, 2.42, .08, 'redglow'); b.lathe(-708.4, 414.4, [(.05, 0), (.05, 2.1)], 's4blk', 5); v = Wd(b, 414.0, 414.8, -708.4); v.disc(.4, 2.5, .42, -.05, .05, 's6yel', 12); units(b, [(-718., 429., 1.6, 2., .8), (-712., 434., 1.4, 1.4, .9)], 3.45)

# ================================================================ Velo on the Boulevard, 448 East
pl('s6vr', '#a0483a', .42); pl('s6vc', '#ddd2bb'); pl('s6vg', '#b7b5ae', .52); mat('s6vs', hx('#b6a488', .52), .88, 'stone', 2., course=.16, block=.55, joint=.012, js=.45, grime=.3, alt=hx('#9c8b71', .52), var=.6)
def velo(b):
    far = b.lod; H = 18.8; fh = 3.35; f0 = 5.0; P = [(-684.4, 418.3), (-654.7, 418.3), (-654.7, 438.), (-664.8, 438.), (-664.8, 466.8), (-645., 466.8), (-644.3, 491.), (-684.4, 491.)]; b.top(P, 18.5, 'roofwhite'); b.top(rect(-664.8, 438., -654.6, 466.8), 5.3, 'tnslab')
    for q in b.walls(P): q.face(0, q.L, -1.5, H, 0, 's6vg' if q.n[1] < -.9 and q.p(0, 0)[2] < 420 else 's6vc')
    E(b, 438., 466.8, -654.6).face(0, 28.8, -1., 5.6, 0, 's6vs'); G_ = dict(frame=(.5, .5, .49), glass=(.20, .32, .42), mirror=.3, lit=.4, cool=.1, blinds=.35); g = lambda q, a, c, y, k, W, m, HH=2.3, p=None, st=G_: q.face(a, c, y, y + k * fh, .03, m, Win(p or c - a, fh, W, HH, .5, 3 if W > 2 else 1, 1, **st), max(1, round((c - a) / (p or c - a))), k)
    # the red corner tower with its flat dark slab
    T = rect(-684.6, 418., -671.2, 432.6); [q.face(0, q.L, -1.5 if q.n[1] < -.5 or q.n[0] < -.5 else H - .4, 22.4, 0, 's6vr' if q.n[1] < -.5 or q.n[0] < -.5 else 's6vg') for q in b.walls(T)]; O = grow(T, 1.); b.extrude(O, 22.7, 23.1, 's6lga', 'roofwhite'); b.top(O, 22.7, 's6lga', down=True, ao=.6); b.extrude(grow(T, -.4), 22.3, 22.75, 's6vg', None)
    n, w = N(b, -684.6, -654.7, 418.), Wd(b, 418., 491., -684.6); L = n.L
    for q, a, c in ((n, L - 3.6, L), (w, 0, 8.6)): q.box(a, c, -1.5, f0 - .1, 0, .06, 's6vs', always=True, bottom=False); g(q, a + .3, c - .3, f0, 5, 2.6, 's6vr', p=3.6 if q is w else None); one(q, a + .5, a + 3.3, 1., 3.4, .08, 's4blk', 3, 1, RM)
    # 400 South: balconies in shade, the grey piers, the name over the arched canopy
    for a, c in ((L - 7.4, L - 3.8), (L - 17.4, L - 13.8), (3.4, 7.)):
        n.face(a, c, f0 - 1.2, H - 1., .02, 's6qd', Pat(c - a, fh, .5, c - a - .5, .06, 2.4, .3, 0, 3, 1, **WQ), 1, 4); [balc(n, a, c, f0 - 1.15 + 3.4 * k, .9, 's6vg') for k in range(4)]
    n.face(0, L - 3.7, -1.5, f0 - 1.4, .03, 's6vs'); g(n, 7.4, 12., f0, 4, 1.8, 's6vg', 1.9, 2.3); g(n, .3, 3.1, f0, 4, 1.6, 's6vg', 1.9); n.face(L - 12.8, L - 8.2, .1, 3., .05, 's4blk', Pat(4.6, 2.9, .1, 4.5, .05, 2.8, .1, 0, 4, 1, **RM), 1, 1); n.box(L - 13., L - 8., 3.3, 3.6, 0, 1.8, 's6slab', always=True); n.face(.8, 7.2, .6, 3., .05, 's6vs', Pat(3.2, 2.4, .5, 2.7, .1, 2.2, .1, 0, 2, 1, **RM), 2, 1)
    n.box(L - 12.4, L - 8.8, 5.6, 7.2, 0, .5, 's5txt', always=True); n.text('Velo', L - 10.6, 5.95, .95, .5, .56, 's4blk', 'Arial', 'bold')
    z1 = 424.; b.extrude(rect(-664., 416.9, -654.2, z1), 18.9, 19.25, 's6lga', 'roofwhite'); b.top(rect(-664., 416.9, -654.2, z1), 18.9, 's6lga', down=True, ao=.6)
    # west side, seen from the pavement: cream over stone, then orange-red bays with white windows
    w.face(8.6, 14.6, -1.5, f0 - .1, .03, 's6vs'); g(w, 10.2, 12.2, f0, 4, .9, 's6vc', 1.6); one(w, 11., 12., 0, 2.2, .06, 's5txt', 1, 1, DK); clawn(w, 10.3, 12.7, 2.3, 2.95, .9, 's6or')
    for a in (21., 34.4, 47.6, 60.4): w.box(a - 5.5, a + 5., -1.5, H - .9, 0, .5, 's6vr', always=True, bottom=False); w.face(a - 5., a + 4.5, f0 - 3.2, f0 - 3.2 + 5 * fh, .53, 's6vr', Win(4.75, fh, 2.3, 1.7, .9, 2, 1, **{**G_, 'blinds': .7}), 2, 5)
    units(b, [(-675., 475., 3., 3., 1.6), (-672., 446., 2., 2., 1.2), (-672., 458., 2., 2., 1.2)], 18.5)

# ================================================================ The sign of Trolley Square, corner of 700 East and 500 South
# The lidar draws it as a line from (-119.2, 660.6) to (-114.2, 663.3), 6.4 m high; the film shows two brown posts wrapped in lit blue lace, between them a lit board under a stepped arch with three lamps.
mat('s6tb', (.045, .018, .016), .5, 'metal', 2.); mat('s6tg', (.005, .02, .20), .5, 'none', 9.); mat('s6ts', (.17, .115, .024), .5, 'none', 9.); kit.GLOW.update({'s6tg', 's6ts'}); mat('s6tw', (1., .97, .85), .5, 'none', 9.); kit.GLOW.add('s6tw'); mat('s6tp', (.24, .23, .19), .5, 'none', 9.); kit.GLOW.add('s6tp'); bk('s6tbr', '#8a4a3c', '#79402f', .5)
def trolleysign(b):
    far = b.lod; A, B_ = (-119.25, 660.55), (-114.15, 663.25); q = wallpq(b, B_, A, (-117.4, 663.4)); L = q.L; r = wallpq(b, A, B_, (-116., 660.4)); base = .75
    if q.n[1] > 0: q, r = r, q
    for u in (0, L):
        q.box(u - .42, u + .42, -.8, base, -.42, .42, 's6slab', always=True, bottom=False); q.box(u - .3, u + .3, base, 6.35, -.3, .3, 's6tb', always=True, bottom=False); q.box(u - .37, u + .37, 6.3, 6.42, -.37, .37, 's6tb', always=True)
        for v in (q, r):
            k = u if v is q else L - u; v.face(k - .2, k + .2, base + .15, 6.2, .31, 's6tg')
            if not far:
                for i in range(8): y = base + .15 + .672 * i; [v.quad([(k + g * .2, y, .325), (k + g * .2, y + .07, .325), (k - g * .2, y + .672, .325), (k - g * .2, y + .602, .325)][::g], v.N(), 's6tb') for g in (1, -1)]
        for g in (-1, 1): p = [q.p(u + g * .31, y, o) for y, o in ((base + .15, -.2), (base + .15, .2), (6.2, .2), (6.2, -.2))]; b.quad(p, q.N(g, 0, 0), 's6tg')
    c = L / 2; at = len(b.P); y0, y1 = 3.3, 5.45; ring = [(.36, y0 - .14), (L - .36, y0 - .14), (L - .36, y1 + .16), (c + 1.75, y1 + .16), (c + 1.6, y1 + .5)] + [(c + 1.25 * math.cos(t), y1 + .5 + .42 * math.sin(t)) for t in np.linspace(0, math.pi, 7)] + [(c - 1.6, y1 + .5), (c - 1.75, y1 + .16), (.36, y1 + .16)]
    for v in (q, r):
        v.poly(ring, .16, 's6tb'); v.face(.55, L - .55, y0, y1, .175, 's6ts')
        if not far: v.face(1.5, L - 1.5, y0 + .85, y0 + 1.3, .18, 's6tp'); v.face(1.9, L - 1.9, y0 + .5, y0 + .7, .18, 's6tp'); [v.box(c + d - .1, c + d + .1, y1 + .62 - abs(d) * .1, y1 + .8 - abs(d) * .1, .16, .3, 's6tw') for d in (-.85, 0, .85)]
    q.edge(ring, -.16, .16, 's6tb'); b.free.append((at, len(b.P)))
    # the low curved brick wall it stands on
    W = [(-125.2, 659.3), (-122.8, 659.6), (-121., 660.3), (-119.2, 660.9), (-116.7, 662.3), (-114.2, 663.8), (-113.2, 666.)]
    for i in range(6):
        for o, v in ((.18, 1), (-.18, -1)): p, t = W[i], W[i + 1]; w = b.wall(p, t) if v > 0 else b.wall(t, p); w.face(0, w.L, -.9, .72, .18, 's6tbr'); w.box(0, w.L, .72, .82, -.0, .24, 's6slab', always=True)

LANDMARKS = [
    LM('shop_217e_400s', '217 East 400 South', (-1250., 360.), 1300.5, shop217, 230, [(-1250., 375.), (-1260., 358.), (-1239., 358.), (-1250., 346.)], 232904091),
    LM('library_square_condo', 'Library Square Condo', (-1187., 347.), 1301.0, librarycondo, 230, [(-1194., 372.), (-1185., 376.), (-1200., 346.), (-1173., 360.), (-1187., 318.)], 595951186),
    LM('alpine_243e_400s', '243 East 400 South', (-1170., 337.), 1301.2, alpine, 200, [(-1170., 352.), (-1163., 337.), (-1170., 323.)], 290968240),
    LM('stoneground_249e', 'Stoneground', (-1153.7, 360.7), 1301.0, stoneground, 240, [(-1153.7, 376.), (-1162., 360.), (-1145.3, 362.), (-1153., 343.)], 227848762),
    LM('charlie_chows_255e', "Charlie Chow's Dragon Grill", (-1136., 361.), 1301.2, charlie, 230, [(-1136., 376.), (-1145.3, 361.), (-1136., 346.)], 227848769),
    LM('oasis_games_275e', 'Oasis Games', (-1114.4, 359.), 1301.3, oasis, 230, [(-1114., 376.), (-1126., 376.), (-1102., 376.), (-1114., 342.)], 227848766),
    LM('church_and_state', 'Church & State', (-1087., 356.), 1301.6, churchstate, 260, [(-1090., 375.), (-1076., 376.), (-1072., 362.), (-1087., 336.)], 227848764),
    LM('seven_eleven_309e', '7-Eleven, 309 East', (-1018., 350.), 1302.7, seven, 260, [(-1020., 366.), (-1034., 361.), (-1006., 361.), (-1007., 342.), (-996., 331.), (-1033., 370.)], 595951177, 595951743),
    LM('block_44', 'Block 44', (-895., 348.), 1304.0, block44, 290, [(-948., 373.), (-914., 372.), (-880., 372.), (-845., 372.), (-830., 350.), (-959., 350.), (-900., 323.)], 705228000, 1509142146, 1509142147, 1509142148, 1509142149),
    LM('quattro_385s', 'Quattro', (-770., 346.), 1306.2, quattro, 340, [(-775., 373.), (-793., 350.), (-793., 330.), (-753., 350.), (-742., 330.), (-770., 319.5)], 1039161385, 1505094452, 1505094453),
    LM('starbucks_421e', 'Starbucks, 421 East', (-747.7, 356.5), 1306.6, starbucks, 230, [(-747., 372.), (-742., 356.), (-753., 356.)], 1039161384),
    LM('betos_435e', "Beto's Mexican Food", (-714., 360.), 1307.2, betos, 260, [(-716., 371.), (-726., 362.), (-702., 361.), (-713., 345.), (-705., 371.)], 595951288),
    LM('encore_489e', 'encore', (-638., 335.), 1308.0, encore, 330, [(-672., 370.), (-640., 370.), (-605., 370.), (-687.5, 330.), (-590., 345.), (-664., 294.)], 704641634, 1507878464, 1507878465, 1507878466),
    LM('avia_330e', 'Avia', (-992., 447.), 1302.0, avia, 245, [(-1028., 414.), (-995., 414.), (-965., 414.), (-1036., 440.), (-1036., 470.), (-947., 445.), (-990., 480.)], 676603225, 1158269574, 1509142151, 1509142152, 1509142153, 1509142154, 1509142155, 1509142156),
    LM('the_shop_350e', 'The Shop, 350 East 400 South', (-928., 440.), 1303.3, theshop, 230, [(-928., 413.), (-940., 435.), (-916., 435.)], 993075597),
    LM('chase_376e', '376 East 400 South', (-878., 432.), 1304.0, chase, 250, [(-880., 417.), (-905., 417.), (-855., 417.), (-914., 432.), (-839., 440.), (-847.6, 406.), (-899.5, 412.5)], 595951356),
    LM('keybank_410e', 'KeyBank, 410 East', (-782., 421.7), 1305.1, keybank, 240, [(-784., 413.), (-793., 421.), (-784., 430.5), (-766.5, 421.)], 455577112, 455577113),
    LM('shop_420e_400s', '420 East 400 South', (-740., 430.), 1306.0, shop420, 240, [(-740., 416.), (-749., 425.), (-731., 422.), (-740., 451.)], 595951493),
    LM('coffee_break_430e', 'Salt Lake Coffee Break', (-714.5, 431.), 1306.5, coffee, 230, [(-714., 415.), (-724., 431.), (-705., 440.), (-714., 447.5)], 595952047),
    LM('velo_448e', 'Velo on the Boulevard', (-666., 455.), 1306.0, velo, 290, [(-676., 416.), (-660., 416.), (-687., 440.), (-687., 470.), (-651., 450.), (-642., 480.), (-665., 493.)], 595952133, 1507570081, 1507570082),
    dict(LM('trolley_square_sign', 'The sign of Trolley Square', (-117., 662.), 1314.0, trolleysign, 200, [(-117., 659.), (-121., 658.), (-112.5, 662.)]), outline=[[(-119.7, 660.), (-113.7, 663.2), (-114.1, 663.9), (-120.1, 660.7)]], skip=[]),
]

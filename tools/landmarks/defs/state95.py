# 95 State at City Creek (2021). Plan: OSM; heights: lidar; faces: "95 State - Salt Lake City, Utah - 4 May 2024.jpg" (Beneathtimp, CC0), "95 State Building SLC 2025.jpg"
# (Weekly-Document8334, CC BY 4.0), "95 State at City Creek, SLC, UT, south side 2024-09-01.jpg" (Xnatedawgx, CC BY-SA 4.0). North and east faces: taken to be alike.
from kit import *
mat('s95white', (.56, .56, .545), .6, 'none', 9., grime=.15); mat('s95rib', (.47, .465, .445), .75, 'none', 3., course=40., block=.6, joint=.09, js=.55, grime=.2); mat('s95wood', (.20, .115, .065), .6, 'wood', 1.8)
G = dict(glass=(.17, .33, .43), mirror=.36, frame=(.10, .16, .19), fw=.035, lit=.32, cool=.6, blinds=.12, capc=(.55, .57, .56))
def state95(b):
    b.m = 's95white'; b.small = .8; b.floodf = lambda x, y, z, n: .02; Y0, TOP, NF = 8.0, 119.5, 26; F = (TOP - Y0) / NF
    S = [(-1483.5, -383.), (-1483.55, -363.8), (-1483.64, -360.7), (-1483.96, -354.5), (-1484.7, -352.8), (-1485.75, -351.7), (-1487.35, -350.85), (-1488.5, -350.65), (-1498.7, -350.0), (-1504.5, -350.05), (-1512.4, -350.57), (-1513.9, -350.9), (-1515.2, -351.6), (-1516.3, -352.7), (-1517.0, -354.4), (-1517.4, -360.5), (-1517.6, -371.4), (-1517.7, -383.)]
    P = cw(S + [(x, -765.7 - z) for x, z in S[-2:0:-1]]); A = Pat(1.5, F, .02, 1.48, .12, F - .95, .05, 0, 1, 1, span=1, spanc=(.075, .17, .215), spanm=.45, top=.13, **G)
    glass = Pat(1.5, F, .02, 1.48, .05, F - .05, .05, 0, 1, 1, top=.13, **{**G, 'glass': (.26, .46, .52), 'mirror': .40, 'room': 2, 'lit': 0., 'blinds': 0.})
    for w in b.walls(P):
        n = max(1, round(w.L / 1.5)); w.face(0, w.L, Y0, Y0 + (NF - 2) * F, 0, 'dark', A, n, NF - 2); w.face(0, w.L, Y0 + (NF - 2) * F, TOP, 0, 'dark', glass, n, 2)
        w.quad([(0, 111., -.25), (w.L, 111., -.25), (w.L, TOP, -.25), (0, TOP, -.25)], w.N(0, 0, -1), 'dark'); w.quad([(0, TOP, -.25), (w.L, TOP, -.25), (w.L, TOP, 0), (0, TOP, 0)], (0, 1, 0), 's95white')
    if not b.lod:
        for k in range(NF + 1): b.moulding(P, Y0 + k * F, [(0, -.07), (.13, -.07), (.13, .07), (0, .07)], 's95white')
    b.top(P, 111., 'roofdark'); b.extrude(rect(-1504., -402., -1485.8, -367.5), 111., 118.1, 'machine', 'roofwhite')
    if not b.lod:                                                              # the steel that carries the glass crown
        for x in (-1513.5, -1504.5):
            for z in range(-410, -355, 9): b.bar((x, 111., z), (x, 117.6, z), .16, 's95white')
        for z in range(-410, -357, 9): b.bar((-1513.5, 117.6, z), (-1504.5, 117.6, z), .14, 's95white'); b.bar((-1513.5, 117.6, z), (-1504.5, 117.6, z + 9), .12, 's95white'); b.bar((-1504.5, 117.6, z), (-1513.5, 117.6, z + 9), .12, 's95white')
        b.bar((-1513.5, 117.6, -410), (-1513.5, 117.6, -356), .16, 's95white'); b.bar((-1504.5, 117.6, -410), (-1504.5, 117.6, -356), .16, 's95white')
    # the lobby stands back behind tall round columns
    b.top(P, Y0 - .1, 's95wood', down=True, ao=.7); b.extrude(P, Y0 - .1, Y0 + .02, 's95white', None); Q = grow(P, -3.6)
    for w in b.walls(Q): w.face(0, w.L, 0, Y0 - .1, 0, 'dark', Pat(2.2, 7.9, .04, 2.16, .05, 7.8, .05, 0, 1, 2, room=2, lit=1., cool=.15, blinds=0., glass=(.36, .42, .42), mirror=.14, frame=(.06, .06, .06), fw=.06))
    C = [(-1515.9, z) for z in (-358., -366.5, -375., -383.5, -392., -400.5)] + [(-1485.2, z) for z in (-358., -366.5, -375., -383.5, -392., -400.5)] + [(x, -351.9) for x in (-1512., -1504., -1496.5, -1489.)]
    for x, z in C: b.lathe(x, z, [(.48, -.3), (.48, Y0 - .1)], 's95white', 12 if not b.lod else 5)
    # the white stone hall that joins it on the north: ribbed, a row of deep openings under the roof
    x0, x1, z0, z1 = -1517.7, -1483.3, -428.7, -413.; H = 16.9
    for d in 'nwe':
        w = b.side(x0, z0, x1, z1, d); n = max(3, round(w.L / 2.6)); w.face(0, w.L, 0, 3.6, 0, 'dark', Pat(w.L / n, 3.6, .1, None, .05, 3.5, .1, 0, 1, 1, room=2, lit=.8, cool=.15, glass=(.4, .45, .45), mirror=.12)); w.face(0, w.L, 3.6, 13.4, 0, 's95rib')
        w.face(0, w.L, 13.4, H, 0, 's95white', Pat(w.L / n, 3.5, .35, w.L / n - .35, .45, 2.75, .7, 0, 1, 1, glass=(.4, .45, .45), mirror=.1, lit=.3, cool=.2, frame=(.2, .11, .06), fw=.05), n, 1)
    b.top(rect(x0, z0, x1, z1), H - .4, 'roof')
LANDMARKS = [dict(id='state_95', name='95 State at City Creek', at=(-1500., -385.), ground=1314.5, fn=state95, flood=(1., .9, .75), refs=[(-1528, -360, 1314.5), (-1500, -340, 1314.6)], skip=[172543251],
    outline=[rect(-1517.7, -428.7, -1483.4, -350.)])]

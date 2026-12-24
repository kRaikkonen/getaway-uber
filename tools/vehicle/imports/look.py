"""Pictures of an imported car: python tools/vehicle/imports/look.py <id> [out folder]  -> shots/imports/<id>.jpg: above as it looks (colours and pictures),
below by class. Then LOOK at it. Blender 4.1, Workbench, about 10 s. The same file runs inside Blender."""
import sys, os, json, gzip
VIEWS = ['front 3/4', 'rear 3/4', 'side', 'front', 'rear', 'head lamp', 'tail lamp', 'wheel', 'cabin', 'under']
if 'bpy' in sys.modules or __name__ != '__main__' or '--' in sys.argv:
    import bpy, numpy as np, mathutils, math
    D, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; J = json.load(open(D + '/car.json')); F = json.load(open(D + '/info.json', encoding='utf-8')); B = gzip.open(D + '/mesh.binz').read(); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    CC = dict(paint=(.75, .75, .78), paint2=(.45, .5, .9), livery=(.9, .75, .5), window=(.2, .6, 1, .35), lens=(.3, 1, 1, .3), amberlens=(1, .6, 0, .5), taillens=(1, .1, .3, .5), lamp=(.1, .9, .3), reflector=(.7, 1, .3), drl=(1, 1, 0), taillamp=(1, 0, 0), interior=(.55, .35, .2), decal=(1, .3, 1), steering=(1, .5, 0), undercarriage=(.25, .2, .25), tyre=(.05, .05, .05), rim=(.35, .6, .85), disc=(.95, .8, .4), hub=(.4, .3, .6), caliper=(1, .2, .1), chrome=(1, 1, 1), mirror=(.5, 1, .9), badge=(1, 0, 1), plate=(1, 1, .6), glossy=(.12, .15, .3), black=(.2, .2, .2), grille=(.1, .4, .4), carbon=(.3, .1, .4), trim=(.95, .55, .3))
    mats = []
    for m in J['materials']:
        two = []
        for by in (0, 1):
            x = bpy.data.materials.new(m['name'] + '_' + str(by)); c = CC.get(m.get('cls'), (1, 0, 1)); q = m['p']['_BaseColor']; g = m['p']['_Surface'] == 1; li = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
            x.diffuse_color = (*c[:3], c[3] if len(c) > 3 else 1) if by else (*[li(v) for v in q[:3]], max(q[3], .12) if g else 1); x.metallic = 0 if by else .5 * m['p']['_Metallic']; x.roughness = .5
            if not by and m['p']['_BaseMap']['f']:
                x.use_nodes = True; n = x.node_tree.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(D + '/tex/' + m['p']['_BaseMap']['f']); x.node_tree.nodes.active = n
                if max(q[:3]) < .9: x.diffuse_color = (*[li(v) for v in q[:3]], 1)
            two.append(x)
        mats.append(two)
    obs = []
    for r in J['renderers']:
        e = J['meshes'][r['mesh']]; n = e['vc']; o = e['off']; P = np.frombuffer(B, '<f4', n * 3, o).reshape(-1, 3) + [r['m'][12], r['m'][13], r['m'][14]]; NN = np.frombuffer(B, '<f4', n * 3, o + 12 * n).reshape(-1, 3); UV = np.frombuffer(B, '<f4', n * 2, o + 24 * n).reshape(-1, 2); s = e['subs'][0]; I = np.frombuffer(B, '<i4', s[1], s[0]).reshape(-1, 3)[:, [0, 2, 1]].ravel()
        me = bpy.data.meshes.new(r['path']); me.vertices.add(n); me.vertices.foreach_set('co', (P[:, [0, 2, 1]]).astype('f4').ravel()); me.loops.add(len(I)); me.loops.foreach_set('vertex_index', I); k = len(I) // 3; me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(k) * 3); u = me.uv_layers.new(); u.data.foreach_set('uv', UV[I].ravel()); me.update(calc_edges=True); me.normals_split_custom_set_from_vertices((NN[:, [0, 2, 1]] / np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9)).tolist())
        ob = bpy.data.objects.new(r['path'], me); me.materials.append(mats[r['mats'][0]][0]); S.collection.objects.link(ob); obs.append((ob, r['mats'][0], J['materials'][r['mats'][0]].get('cls')))
    S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_backface_culling = False; S.display.render_aa = '8'; S.render.resolution_x, S.render.resolution_y = 640, 420; S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = .5; S.world = bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.35, .4, .45); S.render.image_settings.file_format = 'JPEG'
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_start = .02
    # here: x right, y forward (nose at +y), z up
    lo, hi = F['box']; Lf, Lr, H, Wd = -lo[2], hi[2], hi[1], hi[0]; piv = F['pivots']; st = json.load(open(D + '/steer.json')) if os.path.exists(D + '/steer.json') else None; sx = 1 if (F.get('drive') == 'right') else -1; eye = (st['centre'][0], st['centre'][2] - .55, st['centre'][1] + .27) if st else (sx * .36, -.45, .75 * H)
    lamp = [None, None]
    for ob, m, c in obs:
        k = 0 if c in ('lens', 'reflector', 'drl', 'lamp') else 1 if c in ('taillens', 'taillamp') else None
        if k is None: continue
        co = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); co = co[(co[:, 0] < -.35) & ((co[:, 1] > .75 * Lf) if k == 0 else (co[:, 1] < -.75 * Lr))]
        if len(co): lamp[k] = co if lamp[k] is None else np.concatenate([lamp[k], co])
    pl = [np.median(l, 0) if l is not None else np.array(d) for l, d in zip(lamp, ((-.65, Lf - .2, .65), (-.6, -Lr + .1, .8)))]; wh = piv['FL']; T = (0, 0, H * .42)
    cams = [((-3.6, Lf + 3.3, 1.7), T, 56), ((3.6, -Lr - 3.3, 1.9), T, 56), ((-7.5, 0, 1.0), (0, 0, .7), 235 / (Lf + Lr)), ((0, Lf + 5, .95), (0, 0, .5 * H), 100 / H), ((0, -Lr - 5, 1.05), (0, 0, .5 * H), 100 / H), ((pl[0][0] - .5, pl[0][1] + 1.25, pl[0][2] + .15), tuple(pl[0]), 46), ((pl[1][0] - .5, pl[1][1] - 1.25, pl[1][2] + .15), tuple(pl[1]), 46), ((wh[0] - 1.5, -wh[2] + .35, wh[1] + .15), (wh[0], -wh[2], wh[1]), 50), (eye, (eye[0] * .55, eye[1] + 1, eye[2] - .33), 15), ((-1.6, 2.5, -2.6), (0, 0, .3), 32)]
    sh.color_type = 'TEXTURE'                                                                            # Workbench can show a wrong picture on some faces in its first frame: draw two and throw them away
    for i in (0, 1):
        p, t, f = cams[i]; cam.location = p; cam.rotation_euler = (mathutils.Vector(t) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; S.render.filepath = f'{OUT}/warm.jpg'; bpy.ops.render.render(write_still=True)
    for by in (0, 1):
        for ob, m, c in obs: ob.data.materials[0] = mats[m][by]
        sh.color_type = 'MATERIAL' if by else 'TEXTURE'
        for i, (p, t, f) in enumerate(cams):
            cam.location = p; cam.rotation_euler = (mathutils.Vector(t) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f
            for ob, m, c in obs: ob.hide_render = i == 8 and c == 'window' and False
            S.render.filepath = f'{OUT}/{by}_{i}.jpg'; bpy.ops.render.render(write_still=True)
else:
    import subprocess, tempfile, shutil; from PIL import Image, ImageDraw
    H = os.path.dirname(os.path.abspath(__file__)); car = sys.argv[1]; D = sys.argv[2] if len(sys.argv) > 2 else f'{H}/out/{car}'; T = tempfile.mkdtemp(); r = subprocess.run(['D:/blender/blender.exe', '-b', '--factory-startup', '--disable-autoexec', '-P', os.path.abspath(__file__), '--', D, T], capture_output=True, text=True, errors='replace')
    if not os.path.exists(f'{T}/1_{len(VIEWS) - 1}.jpg'): print(r.stdout[-1500:], r.stderr[-3000:]); sys.exit(1)
    w, h = 640, 420; im = Image.new('RGB', (w * 5, h * 4)); d = ImageDraw.Draw(im)
    for by in (0, 1):
        for i, v in enumerate(VIEWS): x, y = (i % 5) * w, (i // 5 + 2 * by) * h; im.paste(Image.open(f'{T}/{by}_{i}.jpg'), (x, y)); d.text((x + 8, y + 6), f'{car} {v}' + (' by class' if by else ''), fill=(255, 255, 0))
    o = f'{H}/../../../shots/imports/{car}.jpg'; im.resize((2400, 1260), Image.LANCZOS).point(lambda v: min(255, int(v * 1.25))).save(o, quality=86); shutil.rmtree(T, ignore_errors=True); print(os.path.abspath(o))

"""Reads a GLB into flat parts in its own world space (a copy of ../glb_parts.py that also takes skins, quantised and sparse accessors, other
triangle modes, a texture's own uv set and transform; points and lines are left out).
load(path) -> J, parts [dict(name, node, mat, pos, nrm, uv, idx)], materials [dict], image(k) -> bytes"""
import json, struct, numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def load(path):
    f = open(path, 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; J = json.loads(f[20:20 + n]); B = f[28 + n:]
    if set(J.get('extensionsRequired', [])) & {'KHR_draco_mesh_compression', 'EXT_meshopt_compression'}: raise SystemExit('compressed meshes (draco/meshopt): decompress the file first')
    def view(k, off, t, count, c, stride=None):
        v = J['bufferViews'][k]; o = v.get('byteOffset', 0) + off; s = stride or v.get('byteStride') or c * t.itemsize
        return np.ndarray((count, c), t, B, o, (s, t.itemsize)).copy()
    def acc(i):
        a = J['accessors'][i]; c = N[a['type']]; t = np.dtype(CT[a['componentType']])
        r = view(a['bufferView'], a.get('byteOffset', 0), t, a['count'], c) if 'bufferView' in a else np.zeros((a['count'], c), t)
        if 'sparse' in a:
            q = a['sparse']; ix = view(q['indices']['bufferView'], q['indices'].get('byteOffset', 0), np.dtype(CT[q['indices']['componentType']]), q['count'], 1)[:, 0]; r[ix] = view(q['values']['bufferView'], q['values'].get('byteOffset', 0), t, q['count'], c)
        return np.maximum(r.astype(np.float32) / np.iinfo(t).max, -1) if a.get('normalized') else r
    def local(x):
        if 'matrix' in x: return np.array(x['matrix'], float).reshape(4, 4).T
        m = np.eye(4); X, Y, Z, W = x.get('rotation', [0, 0, 0, 1])
        R = np.array([[1 - 2 * (Y * Y + Z * Z), 2 * (X * Y - Z * W), 2 * (X * Z + Y * W)], [2 * (X * Y + Z * W), 1 - 2 * (X * X + Z * Z), 2 * (Y * Z - X * W)], [2 * (X * Z - Y * W), 2 * (Y * Z + X * W), 1 - 2 * (X * X + Y * Y)]])
        m[:3, :3] = R * np.array(x.get('scale', [1, 1, 1])); m[:3, 3] = x.get('translation', [0, 0, 0]); return m
    mats = []
    for i, m in enumerate(J.get('materials', []) or [{}]):
        b = m.get('pbrMetallicRoughness', {}); e = m.get('extensions', {}); sg = e.get('KHR_materials_pbrSpecularGlossiness', {}); t = b.get('baseColorTexture') or sg.get('diffuseTexture') or {}; x = t.get('extensions', {}).get('KHR_texture_transform', {})
        def source(t):
            if 'index' not in t: return None
            q = J['textures'][t['index']]; return q.get('source', next((w.get('source') for w in q.get('extensions', {}).values() if isinstance(w, dict) and 'source' in w), None))
        im = source(t)
        col = b.get('baseColorFactor') or sg.get('diffuseFactor') or [1, 1, 1, 1]
        mats.append(dict(i=i, name=m.get('name') or f'mat{i}', color=[float(c) for c in col[:3]], alpha=float(col[3]), mode=m.get('alphaMode', 'OPAQUE'), cut=m.get('alphaCutoff', 0.5), image=im, set=x.get('texCoord', t.get('texCoord', 0)), xf=x, double=bool(m.get('doubleSided')),
                         metal=float(b.get('metallicFactor', 0 if sg else 1)), rough=float(b.get('roughnessFactor', 1 - sg.get('glossinessFactor', 0) if sg else 1)), mr=source(b.get('metallicRoughnessTexture', {})), trans=float(e.get('KHR_materials_transmission', {}).get('transmissionFactor', 0)), emit=max(m.get('emissiveFactor', [0]))))
    # world matrices
    world, names = {}, {}
    def walk(i, M, name):
        x = J['nodes'][i]; world[i] = M = M @ local(x); names[i] = name = name + '/' + (x.get('name') or str(i))
        for c in x.get('children', []): walk(c, M, name)
    for r in J['scenes'][J.get('scene', 0)]['nodes']: walk(r, np.eye(4), '')
    parts = []
    for i, M in world.items():
        x = J['nodes'][i]
        if 'mesh' not in x: continue
        for p in J['meshes'][x['mesh']]['primitives']:
            mode = p.get('mode', 4)
            if mode not in (4, 5, 6): continue                                    # points and lines
            A = p['attributes']; pos = acc(A['POSITION']).astype(np.float64); nr = acc(A['NORMAL']).astype(np.float64) if 'NORMAL' in A else None
            ix = acc(p['indices']).ravel().astype(np.int64) if 'indices' in p else np.arange(len(pos))
            if mode == 5: ix = np.stack([ix[:-2], ix[1:-1], ix[2:]], 1); ix[1::2] = ix[1::2][:, [1, 0, 2]]
            elif mode == 6: ix = np.stack([np.full(len(ix) - 2, ix[0]), ix[1:-1], ix[2:]], 1)
            else: ix = ix[:len(ix) // 3 * 3].reshape(-1, 3)
            if 'skin' in x and 'JOINTS_0' in A:                                   # a skin: the node's own place does not count, only the joints'
                s = J['skins'][x['skin']]; ib = acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1) if 'inverseBindMatrices' in s else np.tile(np.eye(4), (len(s['joints']), 1, 1)); jm = np.stack([world.get(j, np.eye(4)) @ b for j, b in zip(s['joints'], ib)])
                w = acc(A['WEIGHTS_0']).astype(float); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); K = np.einsum('vj,vjab->vab', w, jm[acc(A['JOINTS_0']).astype(int)]); pos = np.einsum('vab,vb->va', K[:, :3, :3], pos) + K[:, :3, 3]
                if nr is not None: nr = np.einsum('vab,vb->va', K[:, :3, :3], nr)
                flip = np.linalg.det(jm[0][:3, :3]) < 0
            else:
                L = M[:3, :3]; d = np.linalg.det(L); pos = pos @ L.T + M[:3, 3]; flip = d < 0
                if nr is not None and abs(d) > 1e-30: nr = nr @ (np.linalg.inv(L) * abs(d) ** (1 / 3))
            if flip: ix = ix[:, ::-1]
            if nr is None: nr = np.zeros_like(pos); g = np.cross(pos[ix[:, 1]] - pos[ix[:, 0]], pos[ix[:, 2]] - pos[ix[:, 0]]); [np.add.at(nr, ix[:, k], g) for k in range(3)]
            nr = nr / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-30); m = p.get('material', 0); mt = mats[m]; key = f"TEXCOORD_{mt['set']}"; key = key if key in A else 'TEXCOORD_0'
            uv = acc(A[key])[:, :2].astype(np.float64) if key in A else np.zeros((len(pos), 2))
            if mt['xf']:
                s, o, a = mt['xf'].get('scale', [1, 1]), mt['xf'].get('offset', [0, 0]), mt['xf'].get('rotation', 0); u, v = uv[:, 0] * s[0], uv[:, 1] * s[1]; uv = np.stack([np.cos(a) * u + np.sin(a) * v + o[0], -np.sin(a) * u + np.cos(a) * v + o[1]], 1)
            parts.append(dict(name=names[i], node=i, mat=m, pos=pos, nrm=nr, uv=uv, idx=ix))
    def image(k): im = J['images'][k]; v = J['bufferViews'][im['bufferView']]; return B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    return J, parts, mats, image

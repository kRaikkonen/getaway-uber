"""Reads a GLB into flat parts in the source's own world space: [(name path, material index, pos, nrm, uv, idx)], materials, images."""
import json, struct, numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def load(path):
    f = open(path, 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; J = json.loads(f[20:20 + n]); B = f[28 + n:]
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = N[a['type']]; t = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or c * t.itemsize
        r = np.lib.stride_tricks.as_strided(np.frombuffer(B, t, count=((a['count'] - 1) * s) // t.itemsize + c, offset=o), (a['count'], c), (s, t.itemsize)).copy(); return r.astype(np.float32) / np.iinfo(t).max if a.get('normalized') else r
    parts = []
    def local(x):
        if 'matrix' in x: return np.array(x['matrix'], float).reshape(4, 4).T
        m = np.eye(4); q = x.get('rotation', [0, 0, 0, 1]); X, Y, Z, W = q; R = np.array([[1 - 2 * (Y * Y + Z * Z), 2 * (X * Y - Z * W), 2 * (X * Z + Y * W)], [2 * (X * Y + Z * W), 1 - 2 * (X * X + Z * Z), 2 * (Y * Z - X * W)], [2 * (X * Z - Y * W), 2 * (Y * Z + X * W), 1 - 2 * (X * X + Y * Y)]]); m[:3, :3] = R * np.array(x.get('scale', [1, 1, 1])); m[:3, 3] = x.get('translation', [0, 0, 0]); return m
    def go(i, M, name):
        x = J['nodes'][i]; M = M @ local(x); name = name + '/' + x.get('name', str(i))
        if 'mesh' in x:
            C = np.linalg.det(M[:3, :3]) * np.linalg.inv(M[:3, :3]).T
            for p in J['meshes'][x['mesh']]['primitives']:
                A = p['attributes']; pos = acc(A['POSITION']) @ M[:3, :3].T + M[:3, 3]; nr = acc(A['NORMAL']) @ C.T if 'NORMAL' in A else np.zeros_like(pos); nr = nr / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
                ix = acc(p['indices']).reshape(-1, 3).astype(np.int64) if 'indices' in p else np.arange(len(pos)).reshape(-1, 3)
                if np.linalg.det(M[:3, :3]) < 0: ix = ix[:, ::-1]; nr = -nr
                parts.append(dict(name=name, mat=p.get('material', 0), pos=pos.astype(np.float32), nrm=nr.astype(np.float32), uv=acc(A['TEXCOORD_0'])[:, :2] if 'TEXCOORD_0' in A else np.zeros((len(pos), 2), np.float32), idx=ix))
        for c in x.get('children', []): go(c, M, name)
    for r in J['scenes'][J.get('scene', 0)]['nodes']: go(r, np.eye(4), '')
    def image(k): im = J['images'][k]; v = J['bufferViews'][im['bufferView']]; return B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    return J, parts, image

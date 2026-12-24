"""Vertex normals anew for models whose own run smoothly round folds (doors' edges, arch lips): each corner takes the mean of the faces round its
place that lie within `fold` degrees of its own, by area, so the large panels stay flat up to their edges. Where the model's own normal
agrees with that (within a few degrees) it is kept: it knows the curve better than the reduced faces do."""
import numpy as np
def creases(V, N, I, scale=1.0, fold=32, near=(5, 13)):
    """V, N per vertex, I (n, 3) triangles; scale: metres per unit. Returns (source vertex of each new one, normals, triangles)."""
    T = V[I]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(g, axis=1); f = g / np.maximum(A, 1e-30)[:, None]
    used, inv = np.unique(I, return_inverse=True); place = np.unique(np.round(V[used] * scale, 5), axis=0, return_inverse=True)[1].ravel()[inv.ravel()]  # of each corner
    o = np.argsort(place, kind='stable'); cnt = np.bincount(place); at = np.r_[0, np.cumsum(cnt)][:-1]; face = np.repeat(np.arange(len(I)), 3)
    k = cnt[place]; a = np.repeat(np.arange(len(place)), k); b = o[np.arange(k.sum()) - np.repeat(np.cumsum(k) - k, k) + np.repeat(at[place], k)]
    e1 = T[face, np.tile([1, 2, 0], len(I))] - T.reshape(-1, 3); e2 = T[face, np.tile([2, 0, 1], len(I))] - T.reshape(-1, 3); ang = np.arccos(np.clip((e1 * e2).sum(1) / np.maximum(np.linalg.norm(e1, axis=1) * np.linalg.norm(e2, axis=1), 1e-30), -1, 1))
    w = (A[face[b]] * ang[b]) * ((f[face[a]] * f[face[b]]).sum(1) > np.cos(np.radians(fold))); n = np.stack([np.bincount(a, w * f[face[b], c], len(place)) for c in range(3)], 1); l = np.linalg.norm(n, axis=1); n = np.where(l[:, None] > 0, n / np.maximum(l, 1e-30)[:, None], f[face])
    s = N[I.ravel()]; s = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); s = s * np.where((s * n).sum(1) < 0, -1, 1)[:, None]; d = np.degrees(np.arccos(np.clip((s * n).sum(1), -1, 1))); t = np.clip((d - near[0]) / (near[1] - near[0]), 0, 1)[:, None]; n = s * (1 - t) + n * t; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    key = np.c_[I.ravel(), np.round(n * 1000).astype(int)]; _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return I.ravel()[first], n[first], back.reshape(-1, 3)
def calm(V, n, I, scale=1.0, fold=24, rounds=5, reach=0.05):
    """Evens out the small wobble left in the normals (a reduced mesh zigzags along soft creases): each takes on half of what its near neighbours say, never across a fold."""
    pl = np.unique(np.round(V * scale, 5), axis=0, return_inverse=True)[1].ravel(); e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); o = np.argsort(pl, kind='stable'); same = pl[o][1:] == pl[o][:-1]; e = np.concatenate([e, np.c_[o[1:][same], o[:-1][same]]])
    e = np.unique(np.sort(e, 1), axis=0); e = np.concatenate([e, e[:, ::-1]]); d = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) * scale; w0 = np.exp(-(d / reach) ** 2); c = np.cos(np.radians(fold))
    for _ in range(rounds):
        w = w0 * ((n[e[:, 0]] * n[e[:, 1]]).sum(1) > c); m = np.stack([np.bincount(e[:, 0], w * n[e[:, 1], k], len(n)) for k in range(3)], 1) + n * 1e-6; s = np.bincount(e[:, 0], w, len(n))[:, None]; k_ = s / (s + 1); q = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12); n = n * (1 - 0.6 * k_) + q * 0.6 * k_; n /= np.linalg.norm(n, axis=1, keepdims=True)
    return n

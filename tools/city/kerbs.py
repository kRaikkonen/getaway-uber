# Where the kerbs really are: cross-sections of the lidar ground every 3 m along each street, smoothed along it; the kerb is the first
# lasting step of 7 cm or more on the way out. Raised ground in the middle is a median.
import numpy as np, math, geo, layout as Y
from scipy import ndimage as ndi
from shapely.geometry import LineString
F = Y.F
U = np.arange(-26, 26.01, .25); MID = len(U) // 2

def sections(p, step=3.):
    l = LineString(p); n = max(2, int(l.length / step)); s = (np.arange(n) + .5) * l.length / n; c = np.array([l.interpolate(v).coords[0] for v in s]); a = np.array([l.interpolate(max(0, v - 2)).coords[0] for v in s]); b = np.array([l.interpolate(min(l.length, v + 2)).coords[0] for v in s]); t = b - a; t /= np.hypot(*t.T)[:, None]; nn = np.stack([-t[:, 1], t[:, 0]], 1); return s, c, t, nn

_d = None
def ground():
    global _d
    if _d is None: _d = np.asarray(geo.lidar('dem'))
    return _d
def profile(c, nn):
    D = ground(); x = c[:, None, 0] + nn[:, None, 0] * U; y = c[:, None, 1] + nn[:, None, 1] * U
    return ndi.map_coordinates(D, [(y - F['z0']) * 2 - .5, (x - F['x0']) * 2 - .5], order=1, mode='nearest')

def measure(p, guess, step=3., clear=0.):
    """Per station: distance to the kerb left (-) and right (+), and the median's two edges (nan where none)."""
    s, c, t, nn = sections(p, step); H = profile(c, nn); H = H - np.median(H[:, MID - 8:MID + 9], axis=1)[:, None]; H = ndi.uniform_filter1d(H, 5, axis=0, mode='nearest')
    n = len(s); L, R, m0, m1 = (np.full(n, np.nan) for _ in range(4)); dU = .25; k = 3                          # a step is judged over 0.75 m
    for i in range(n):
        h = H[i]; g = h[k:] - h[:-k]                                                                             # rise over k cells, at U[j + 1.5 cells]
        for sg in (1, -1):
            lim = guess * .5 + 7; lo = max(2.6, guess * .5 - 6, clear); lim = max(lim, clear + 7); best = None
            js = range(MID + int(lo / dU), min(len(U) - 14, MID + int(lim / dU))) if sg > 0 else range(MID - int(lo / dU), max(14, MID - int(lim / dU)), -1)
            for j in js:
                a = h[j - 4 * sg]; b = h[j + 4 * sg]; slope = (h[j - 6 * sg] - h[j - 12 * sg]) / 1.5             # the road's own cross fall must be taken off
                st = (b - a) - slope * 2.0
                if st > .075 and abs(slope) < .09:
                    # the steepest place near here
                    js2 = np.arange(j - 2, j + 7) if sg > 0 else np.arange(j - 6, j + 3); r = np.abs(h[js2 + 1] - h[js2 - 1]); q = js2[r.argmax()]; best = U[q]; break
            (R if sg > 0 else L)[i] = best if best is not None else np.nan
        # the middle: a plateau between two opposite steps
        c0 = h[MID - 28:MID + 29]; u0 = U[MID - 28:MID + 29]; ref = np.nanpercentile(c0, 30); up = c0 > ref + .07
        if up[20:37].sum() >= 3:
            j = 28 if up[28] else 20 + int(np.nonzero(up[20:37])[0][len(np.nonzero(up[20:37])[0]) // 2]); a = b = j
            while a > 0 and up[a - 1]: a -= 1
            while b < len(up) - 1 and up[b + 1]: b += 1
            if a > 1 and b < len(up) - 2 and .7 < u0[b] - u0[a] < 12.5: m0[i], m1[i] = u0[a], u0[b]
    return s, L, R, m0, m1

def smooth(v, win=9):
    """Median over neighbours, gaps bridged."""
    n = len(v); o = np.full(n, np.nan)
    for i in range(n): w = v[max(0, i - win):i + win + 1]; w = w[~np.isnan(w)]; o[i] = np.median(w) if len(w) >= 3 else np.nan
    if np.isnan(o).all(): return o
    i = np.arange(n); g = ~np.isnan(o); return np.interp(i, i[g], o[g])

if __name__ == '__main__':
    import pickle, collections
    st = pickle.load(open(geo.C + 'state.pkl', 'rb')); by = collections.defaultdict(list)
    for e in st['edges']:
        if e['m']['t'] == 'alley' or e['len'] < 60: continue
        s, L, R, a, b = measure(e['p'], e['w']); k = (s > 18) & (s < e['len'] - 18); med = ~np.isnan(a) & k; by[e['m']['n'] or e['m']['t']].append((e['len'], e['w'], np.nanmedian(L[k]) if (~np.isnan(L[k])).any() else np.nan, np.nanmedian(R[k]) if (~np.isnan(R[k])).any() else np.nan, np.isnan(L[k]).mean(), med.sum() / max(k.sum(), 1), np.nanmedian((b - a)[med]) if med.any() else 0))
    for n, v in sorted(by.items(), key=lambda t: -sum(q[0] for q in t[1])): v = np.array(v); print(f"{n[:22]:22s} km {v[:,0].sum()/1000:4.1f} guess {np.median(v[:,1]):5.1f}  L {np.nanmedian(v[:,2]):6.1f} R {np.nanmedian(v[:,3]):5.1f} width {np.nanmedian(v[:,3]-v[:,2]):5.1f} (p10 {np.nanpercentile(v[:,3]-v[:,2],10):4.1f} p90 {np.nanpercentile(v[:,3]-v[:,2],90):4.1f}) missing {np.nanmean(v[:,4]):.2f} median share {v[:,5].mean():.2f} width {np.median(v[:,6]):.1f}")

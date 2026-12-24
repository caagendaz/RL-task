#!/usr/bin/env python3
"""solve.py <data_dir> <out.json> [--no-balance]   reference tracker; reads only the shipped frames and cell lists.

Each frame is cut into fragments small enough not to span two cells side by side. A fragment takes its family (start cell) from the frame before,
after it is moved back by the shift of its neighbours. Then a balance rule: when a cell snaps in two, one half can swing onto the place of a
neighbour, so if one family loses the area of a fragment while the family next to it gains the same area, the fragment is handed back."""
import glob, json, os, sys, warnings
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage.feature import peak_local_max
from skimage.segmentation import watershed
warnings.filterwarnings('ignore'); BALANCE = '--no-balance' not in sys.argv


def cut(path, width=3):
    a = np.array(Image.open(path)).astype(float); g = nd.gaussian_filter(a, .7); med = np.median(g)
    fg = nd.binary_opening(g < med * .95, iterations=2); m = fg & (g - nd.gaussian_filter(np.minimum(a, med), 10) < 2)
    f = g / 10 - nd.gaussian_filter(nd.distance_transform_edt(m), 1)
    p = peak_local_max(-f, min_distance=4, labels=nd.label(m)[0], exclude_border=False); k = np.zeros(m.shape, int); k[tuple(p.T)] = range(1, len(p) + 1)
    L = watershed(f, k, mask=m); n = len(p) + 1; mid = nd.median(g, L, range(n)); I, J, V = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):   # join fragments whose shared edge is as dark as their inside
        s = np.roll(L, (-dy, -dx), (0, 1)); q = (L > 0) & (s > 0) & (L != s); y, x = np.nonzero(q)
        I.append(np.minimum(L[q], s[q])); J.append(np.maximum(L[q], s[q])); V.append((g[y, x] + g[(y + dy) % g.shape[0], (x + dx) % g.shape[1]]) / 2)
    I, J, V = map(np.concatenate, (I, J, V)); key, inv = np.unique(I.astype(np.int64) * n + J, return_inverse=True); c = np.bincount(inv)
    o = np.lexsort((V, inv)); edge = V[o][np.r_[0, np.cumsum(c)[:-1]] + c // 3]; i, j = key // n, key % n; join = (edge < np.maximum(mid[i], mid[j])) & (c >= width)
    lab = connected_components(sp.coo_matrix((np.ones(join.sum()), (i[join], j[join])), (n, n)), directed=False)[1] + 1; lab[0] = 0
    L = np.unique(np.where(L > 0, lab[L], 0), return_inverse=True)[1].reshape(L.shape); L[np.bincount(L.ravel())[L] < 40] = 0; return L


def centre(L):
    n = L.max() + 1; y, x = np.nonzero(L); l = L[y, x]; ar = np.maximum(np.bincount(l, minlength=n), 1); return n, y, x, l, ar, np.bincount(l, y, n) / ar, np.bincount(l, x, n) / ar


def link(a):
    P, L = a; n, ys, xs, l, ar, cy, cx = centre(L); m, _, _, _, ap, py, px = centre(P); ids = np.arange(1, n); sh = np.zeros((n, 2)); C = np.c_[cy, cx][ids]
    nb = cKDTree(C).query(C, k=min(12, n - 1))[1]
    for _ in range(4):
        o = P[np.clip(np.round(ys - sh[l, 0]).astype(int), 0, P.shape[0] - 1), np.clip(np.round(xs - sh[l, 1]).astype(int), 0, P.shape[1] - 1)]; k = o > 0
        W = sp.coo_matrix((np.ones(k.sum()), (l[k], o[k])), (n, m)).tocsr(); best = np.asarray(W.argmax(1)).ravel(); bc = W.max(1).toarray().ravel()
        d = np.c_[cy - py[best], cx - px[best]]; d[~((best > 0) & (bc > .6 * ar) & (np.abs(ap[best] - ar) < .25 * ar))] = np.nan
        q = np.nanmedian(d[ids][nb], 1); q[np.isnan(q)] = 0; sh[ids] = q
    return W


def step(L0, L1, W, fam, n, reach=90, near=26, growth=1.01):
    """families of the fragments in L1, from those in L0"""
    a0, a1 = (c[4] * (np.arange(c[0]) > 0) for c in (centre(L0), centre(L1))); c0, c1 = (np.c_[centre(L)[5:]] for L in (L0, L1))
    T = np.zeros((len(a1), n)); r, c = W.nonzero(); v = np.asarray(W[r, c]).ravel(); k = fam[c] >= 0; np.add.at(T, (r[k], fam[c[k]]), v[k]); new = np.where(T.sum(1) > 0, T.argmax(1), -1)
    if not BALANCE: return new
    got, best = np.asarray(W.sum(0)).ravel(), np.asarray(W.argmax(0)).ravel(); mv = np.where((got > .5 * a0)[:, None], c1[best] - c0, np.nan)
    sh = np.nanmedian(mv[cKDTree(c0).query(c0, k=min(12, len(c0)))[1]], 1); p0 = c0 + np.nan_to_num(sh); t0, t1 = cKDTree(p0), cKDTree(c1); moved = set()
    for _ in range(3):
        cand = []
        for f in range(1, len(a1)):
            y = new[f]
            if a1[f] < 120 or y < 0 or f in moved or T[f, y] > .5 * a1[f]: continue   # only fragments that sit badly on their own family
            I, J = t0.query_ball_point(p := c1[f], reach), t1.query_ball_point(p, reach); d = np.zeros(n + 1); np.add.at(d, new[J], a1[J]); np.add.at(d, fam[I], -growth * a0[I])
            if d[y] < .45 * a1[f]: continue
            for x in {fam[q] for q in I if np.hypot(*(p0[q] - p)) < near and fam[q] >= 0 and fam[q] != y}:
                g = (abs(d[y]) + abs(d[x]) - abs(d[y] - a1[f]) - abs(d[x] + a1[f])) / a1[f] / 2
                if g > .7: cand.append((g, f, x, y))
        used = set()
        for g, f, x, y in sorted(cand, reverse=True):
            if not used & {x, y}: new[f] = x; moved.add(f); used |= {x, y}
        if not cand: break
    return new


def film(d, ex):
    frames = sorted(glob.glob(f'{d}/minute_*.png')); S = list(ex.map(cut, frames, chunksize=8)); W = list(ex.map(link, zip(S[:-1], S[1:]), chunksize=8))
    start, end = (pd.read_csv(f'{d}/{n}_cells.csv') for n in ('start', 'end')); n = len(start)
    g = nd.gaussian_filter(np.array(Image.open(frames[0])).astype(float), .7); k = np.zeros(g.shape, int); k[start.y, start.x] = range(1, n + 1); G = watershed(g, k, mask=S[0] > 0)
    S[0] = G; W[0] = link((G, S[1])); fam = np.arange(-1, G.max())   # start from the outlines of the listed cells
    for i in range(1, len(S)): fam = step(S[i - 1], S[i], W[i - 1], fam, n)
    ans = {}
    for r in end.itertuples():
        w = S[-1][max(r.y - 4, 0):r.y + 5, max(r.x - 4, 0):r.x + 5].ravel(); q = fam[w[w > 0]]; q = q[q >= 0]; ans[r.cell] = start.cell[int(np.bincount(q).argmax())] if len(q) else None
    return ans


def main(f):
    with ProcessPoolExecutor(1) as ex: return film(f'{sys.argv[1]}/{f}', ex)


if __name__ == '__main__':
    names = sorted(os.path.basename(p) for p in glob.glob(f'{sys.argv[1]}/film_*'))
    with ThreadPoolExecutor(4) as pool: json.dump(dict(zip(names, pool.map(main, names))), open(sys.argv[2], 'w'), indent=0)

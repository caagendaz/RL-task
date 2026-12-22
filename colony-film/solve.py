#!/usr/bin/env python3
"""solve.py <data_dir> <out.json> [--plain]   reference tracker; reads only the shipped frames and cell lists.

Each frame is cut into fragments that are kept small enough not to span two cells side by side. Every fragment is linked to the last three
frames after moving it by the shift of its neighbours, because the colony pushes itself outwards. Fragments carry the start cell forwards.
--plain links each fragment by simple overlap with the frame before, without the shift."""
import json, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage.feature import peak_local_max
from skimage.segmentation import watershed
warnings.filterwarnings('ignore'); D = sys.argv[1]; PLAIN = '--plain' in sys.argv; LAGS = (1,) if PLAIN else (1, 2, 3)


def cut(t, width=3):
    a = np.array(Image.open(f'{D}/frame_{t:03d}.png')).astype(float); g = nd.gaussian_filter(a, .7); med = np.median(g)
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
    for _ in range(1 if PLAIN else 4):
        o = P[np.clip(np.round(ys - sh[l, 0]).astype(int), 0, P.shape[0] - 1), np.clip(np.round(xs - sh[l, 1]).astype(int), 0, P.shape[1] - 1)]; k = o > 0
        W = sp.coo_matrix((np.ones(k.sum()), (l[k], o[k])), (n, m)).tocsr(); best = np.asarray(W.argmax(1)).ravel(); bc = W.max(1).toarray().ravel()
        d = np.c_[cy - py[best], cx - px[best]]; d[~((best > 0) & (bc > .6 * ar) & (np.abs(ap[best] - ar) < .25 * ar))] = np.nan
        q = np.nanmedian(d[ids][nb], 1); q[np.isnan(q)] = 0; sh[ids] = q
    return W


if __name__ == '__main__':
    with ProcessPoolExecutor() as ex:
        S = list(ex.map(cut, range(201), chunksize=8)); pairs = [(i - g, i) for i in range(1, 201) for g in LAGS if i >= g]
        W = dict(zip(pairs, ex.map(link, [(S[a], S[b]) for a, b in pairs], chunksize=16)))
    start, end = (pd.read_csv(f'{D}/{n}_cells.csv') for n in ('start', 'end'))

    def cells(t, tab):   # outline of each listed cell: flood the frame from the given points, bright gaps last
        g = nd.gaussian_filter(np.array(Image.open(f'{D}/frame_{t:03d}.png')).astype(float), .7); k = np.zeros(g.shape, int); k[tab.y, tab.x] = range(1, len(tab) + 1)
        return watershed(g, k, mask=S[t] > 0)
    share = lambda L, M, m: sp.coo_matrix((np.ones(((L > 0) & (M > 0)).sum()), (L[(L > 0) & (M > 0)], M[(L > 0) & (M > 0)] - 1)), (L.max() + 1, m)).tocsr()
    C = [sp.coo_matrix(share(S[0], cells(0, start), len(start))).tocsr()]; C[0] = (sp.diags(1 / np.maximum(np.asarray(C[0].sum(1)).ravel(), 1)) @ C[0]).tocsr()
    for i in range(1, 201):
        M = sum(W[i - g, i] @ C[i - g] / g for g in LAGS if i >= g); s = np.asarray(M.sum(1)).ravel(); M = (sp.diags(1 / np.maximum(s, 1e-9)) @ M).tocsr(); M.data[M.data < .02] = 0; M.eliminate_zeros(); C.append(M)
    ans = {}
    for r in end.itertuples():
        w = S[-1][max(r.y - 4, 0):r.y + 5, max(r.x - 4, 0):r.x + 5].ravel(); ans[r.cell] = start.cell[int(np.asarray(C[-1][w[w > 0]].sum(0)).ravel().argmax())]
    json.dump(ans, open(sys.argv[2], 'w'), indent=0)

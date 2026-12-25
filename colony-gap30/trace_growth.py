#!/usr/bin/env python3
"""trace_growth.py <data_dir> <out.json>   reference method for pictures 30 minutes apart. It reads only the shipped pictures and cell points.

1. Outlines and seeding come from ../colony-pics/solve_pictures.py.
2. Growth is very regular: a cell that does not divide gets longer by the same factor, with a spread of a few percent, and long cells almost always divide.
   So the length of a cell says a lot about which cell it becomes. Links are chosen for all cells of a step at once by an integer programme over -2 log likelihoods
   of position, direction, growth, division, brightness and width.
3. The motion between two pictures is larger than a cell, so a whole area can slip by a row. Each step therefore starts from many motions (stretched and shifted), and each area keeps the one that fits best.
4. Three settings vote for each end cell.
Everything was set on the colony in archive folder 02, which is not part of the task."""
import csv, glob, json, os, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd, sparse as sp
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'colony-pics')]
from solve_pictures import outline, rods, seeded
BASE = dict(s0=22., ds=2.5, s1=7., sl=.05, sl2=.12, so=.25, so2=.8, ld=47., wd=3., miss=22., orph=26., ka=1.3, edge=6., iters=10, cut=30., mu=.9, cap=10., pcap=8., cw=1.)
SETTINGS = [{}, dict(cw=.5, ld=44.), dict(sl=.07, s1=6.)]
SHIFTS = [np.array([np.cos(t), np.sin(t)]) for t in np.arange(8) * np.pi / 4]
# how brightness (mean, darkest point, spread) and width, relative to the neighbours, pass from a cell to its descendants half an hour later
CB = np.array([[.41, .27, -.11, -.27], [-.13, -.07, .02, .09], [-.08, -.07, .11, -.01], [-.27, -.19, .04, .42]])
C1 = np.array([[2.79, -2.15, -1.39, .32], [-2.15, 3.19, 1.23, .31], [-1.39, 1.23, 2., -1.], [.32, .31, -1., 2.03]])
C0 = np.array([[2.46, -2.02, -1.33, .56], [-2.02, 3.14, 1.21, .2], [-1.33, 1.21, 1.96, -.98], [.56, .2, -.98, 1.73]])


def looks(img, S, r):
    img = img.astype(float); ids, c, _, l, a = r; inner = np.where(nd.minimum_filter(S, 3) == nd.maximum_filter(S, 3), S, 0)
    F = np.c_[nd.mean(img, inner, ids), nd.minimum(nd.gaussian_filter(img, 1), S, ids), nd.standard_deviation(img, inner, ids), a / np.maximum(l, 9)]
    F = np.where(np.isfinite(F), F, np.nanmedian(F, 0)); near = cKDTree(c).query(c, k=min(16, len(c)))[1][:, 1:]; F = F - np.median(F[near], 1)
    return np.clip(F / (np.percentile(abs(F), 68, axis=0) + 1e-9), -2.5, 2.5)


def looks_cost(a, b):
    e = b[None] - (a @ CB)[:, None]; return np.einsum('nmi,ij,nmj->nm', e, C1, e) - np.einsum('mi,ij,mj->m', b, C0, b)[None] - .519


def smooth(p, obs, ok, K):
    """a locally affine motion field, robust to wrong links"""
    k = min(K, ok.sum()); dd, ii = cKDTree(p[ok]).query(p, k=k); po, oo = p[ok], obs[ok]
    X = np.concatenate([np.ones((len(p), k, 1)), po[ii] - p[:, None]], 2); Y = oo[ii]; b = np.exp(-(dd / (dd.max(1, keepdims=True) * .7 + 1e-9)) ** 2); W = b.copy()
    for _ in range(4):
        M = np.einsum('nki,nk,nkj->nij', X, W, X) + 1e-6 * np.eye(3); R = np.linalg.solve(M, np.einsum('nki,nk,nkj->nij', X, W, Y)); W = b / (1 + (np.linalg.norm(Y - X @ R, axis=2) / 4) ** 2)
    return R[:, 0], R[:, 1:].transpose(0, 2, 1)


def link(A, B, gap, prm, start, it0=0, iters=None):
    """start: predicted position and deformation at every cell of A. Returns the parent of every cell of B, the motion field, and the cost of each cell of A."""
    o = {**BASE, **prm}; _, p, u, l0, a0, f0 = A; _, q, v, l1, a1, f1 = B; l0, l1 = np.maximum(l0, 9), np.maximum(l1, 9); lg = np.log(2) * gap / 65; n, m = len(p), len(q); iters = iters or o['iters']; mu = o['mu'] * lg
    pred, jac = start; x = np.clip((l0 - o['ld'] * 2 ** ((25 - gap) / 65)) / o['wd'], -30, 30)
    stay, div = np.minimum(2 * np.log1p(np.exp(x)), o['pcap']), np.minimum(2 * np.log1p(np.exp(-x)), o['pcap']); look = o['cw'] * looks_cost(f0, f1); T = cKDTree(q); hi, lo = q.max(0) + 4, q.min(0) - 4
    for it in range(iters):
        sig = max(o['s1'], o['s0'] - o['ds'] * (it + it0)); w = np.einsum('nij,nj->ni', jac, u); w /= np.linalg.norm(w, axis=1, keepdims=True); perp = np.c_[-w[:, 1], w[:, 0]]; L = []; C = []
        near = T.query_ball_point(pred, 2.6 * sig + 18)
        for i in range(n):
            c = np.array(near[i], int)
            if not len(c): continue
            d = q[c] - pred[i]; turn = 1 - (v[c] @ w[i]) ** 2
            k = (d ** 2).sum(1) / sig ** 2 + turn / o['so'] + np.minimum(((np.log(l1[c] / l0[i]) - mu) / o['sl']) ** 2, o['cap']) + stay[i] + look[i, c]; g = k < o['cut']
            L += [(i, j, -1) for j in c[g]]; C += k[g].tolist()
            h = l0[i] * np.exp(lg) / 4; along, across = d @ w[i], d @ perp[i]; half = []
            for z in (1, -1): k = ((along - z * h) / (sig * o['ka'])) ** 2 + (across / sig) ** 2 + turn / o['so2']; s = np.where(k < o['cut'])[0]; half.append([(k[a], a) for a in s[np.argsort(k[s])][:8]])
            for k1, a in half[0]:
                for k2, b in half[1]:
                    if a == b: continue
                    k = .7 * (k1 + k2) + min(((np.log((l1[c[a]] + l1[c[b]]) / l0[i]) - mu - .05) / o['sl']) ** 2, o['cap']) + min((np.log(l1[c[a]] / l1[c[b]]) / (2 * o['sl2'])) ** 2, o['cap']) + div[i] + look[i, c[a]] + look[i, c[b]]
                    if k < o['cut'] + 6: L.append((i, c[a], c[b])); C.append(k)
        L = np.array(L); C = np.array(C); N = len(L); two = L[:, 2] >= 0; r = np.r_[L[:, 0], n + L[:, 1], n + L[two, 2]]; cc = np.r_[np.arange(N), np.arange(N), np.where(two)[0]]; M = sp.coo_matrix((np.ones(len(r)), (r, cc)), (n + m, N)).tocsr()
        # every child explained and every parent followed is rewarded; a parent that is about to leave the picture need not be
        margin = np.minimum(pred - lo, hi - pred).min(1); reward = o['orph'] * (1 + two) + np.where(margin < o['edge'] + l0 / 4, 0., o['miss'])[L[:, 0]]; last = it == iters - 1
        res = milp(C - reward, constraints=LinearConstraint(M, -np.inf, 1), bounds=Bounds(0, 1), integrality=np.full(N, float(last)), options={'time_limit': 10}); z = res.x > .5; S = L[z]
        par = np.full(m, -1); par[S[:, 1]] = S[:, 0]; t = S[:, 2] >= 0; par[S[t, 2]] = S[t, 0]; obs = np.full((n, 2), np.nan); one = S[~t]; obs[one[:, 0]] = q[one[:, 1]]
        tw = S[t]; w1, w2 = a1[tw[:, 1], None], a1[tw[:, 2], None]; obs[tw[:, 0]] = (q[tw[:, 1]] * w1 + q[tw[:, 2]] * w2) / (w1 + w2)
        if not last: pred, jac = smooth(p, obs, np.isfinite(obs[:, 0]), max(10, 30 - 3 * (it + it0)))
    cost = np.full(n, o['cut']); cost[S[:, 0]] = C[z]; lost = par < 0
    if lost.any(): par[lost] = cKDTree(pred).query(q[lost])[1]
    return par, (pred, jac), cost


def step(A, B, gap, prm, prev):
    p = A[1]
    if prev is None: s = np.sqrt(B[4].sum() / A[4].sum()); start = (p - p.mean(0)) * s + B[1].mean(0), np.tile(np.eye(2) * s, (len(p), 1, 1))
    else: R, J = smooth(prev[0], prev[0] + prev[1], np.ones(len(prev[0]), bool), 40); i = cKDTree(prev[0]).query(p)[1]; start = p + R[i] - prev[0][i] + np.einsum('nij,nj->ni', J[i] - np.eye(2), p - prev[0][i]), J[i]
    par, best, cost = link(A, B, gap, prm, start); near = cKDTree(p).query(p, k=min(20, len(p)))[1]; i = np.arange(len(p))
    for stretch, shift in (((.25, .5, .8, -.25), 22), ((.25,), 12)):
        F, Q = [best], [cost[near].mean(1)]; mv = best[0] - p
        for s in [best[0] + mv * f for f in stretch] + [best[0] + shift * d for d in SHIFTS]: _, f, c = link(A, B, gap, prm, (s, best[1]), 4, 4); F.append(f); Q.append(c[near].mean(1) + .5)
        w = np.argmin(Q, 0); par, best, cost = link(A, B, gap, prm, (np.array([f[0] for f in F])[w, i], np.array([f[1] for f in F])[w, i]), 5, 5)
    return par, (p, best[0] - p)


def film(job):
    d, S, prm = job; pics = sorted(glob.glob(f'{d}/minute_*.png')); img = [np.array(Image.open(p)) for p in pics]; t = [int(p[-7:-4]) for p in pics]; S = list(S)
    pts = lambda n: {r['cell']: (int(r['y']), int(r['x'])) for r in csv.DictReader(open(f'{d}/{n}_cells.csv'))}
    S[0], first = seeded(S[0], pts('start'), img[0]); S[0] = np.where(np.isin(S[0], list(first)), S[0], 0); S[-1], last = seeded(S[-1], pts('end'), img[-1])
    fr = [(*(r := rods(s)), looks(a, s, r)) for a, s in zip(img, S)]; fam = np.array([first[i] for i in fr[0][0]]); prev = None
    for k in range(len(fr) - 1): par, prev = step(fr[k], fr[k + 1], t[k + 1] - t[k], prm, prev); fam = fam[par]
    return {last[i]: str(f) for i, f in zip(fr[-1][0], fam) if i in last}


if __name__ == '__main__':
    F = sorted(glob.glob(f'{sys.argv[1]}/film_*')); P = [sorted(glob.glob(f'{d}/minute_*.png')) for d in F]; ans = {}; k = len(SETTINGS)
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        S = iter(list(ex.map(outline, sum(P, [])))); S = [[next(S) for _ in p] for p in P]; T = list(ex.map(film, [(d, s, prm) for d, s in zip(F, S) for prm in SETTINGS]))
    for i, d in enumerate(F): V = T[k * i:k * i + k]; ans[os.path.basename(d)] = {e: Counter(v.get(e) for v in V).most_common(1)[0][0] for e in V[0]}
    json.dump(ans, open(sys.argv[2], 'w'), indent=0)

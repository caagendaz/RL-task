#!/usr/bin/env python3
"""solve.py <data_dir> <out.json> [--verbose]   reference solver; reads only the shipped files.
Shortcuts for the self-test: --no-loss ignores deleted mutations, --no-phase compares copy number without haplotypes.

SNPs -> joint segments -> one phase per segment across samples -> purity and ploidy -> average mutated copies per tumour cell for
every mutation -> clusters -> tree -> drivers, seeding routes and copy losses.
"""
import itertools, json, sys
import numpy as np, pandas as pd
from scipy.special import gammaln
S = ['primary_1', 'primary_2', 'primary_3', 'liver', 'lung', 'node']; J = len(S)
V = '--verbose' in sys.argv
say = lambda *a: print(*a) if V else None


def segments(snp, R, D, X):
    """Change points per chromosome on 2 Mb windows of log ratio and allele imbalance, all samples together."""
    out = []
    for c, ix in snp.groupby('chrom').indices.items():
        w = snp.pos.values[ix] // 2_000_000; u = np.unique(w); F = np.zeros((len(u), 2 * J)); n = np.zeros(len(u))
        for k, x in enumerate(u):
            i = ix[w == x]; n[k] = len(i); F[k, :J] = R[i].mean(0) / SD
            d = D[i]; e = ((X[i] - d * .49) ** 2 - d * .25) / (d * .25) ; F[k, J:] = np.sign(e.mean(0)) * np.sqrt(abs(e.mean(0))) / 1.2
        cs = np.vstack([np.zeros(2 * J), np.cumsum(F * n[:, None], 0)]); c2 = np.concatenate([[0], np.cumsum((F ** 2 * n[:, None]).sum(1))]); cn = np.concatenate([[0], np.cumsum(n)])
        L = len(u); best = np.full(L + 1, np.inf); best[0] = -PEN; prev = np.zeros(L + 1, int)
        for b in range(1, L + 1):
            for a in range(0, b):
                if b - a < 3 and not (a == 0 and b == L): continue
                m = cn[b] - cn[a]; cost = c2[b] - c2[a] - ((cs[b] - cs[a]) ** 2).sum() / m + PEN + best[a]
                if cost < best[b]: best[b], prev[b] = cost, a
        b = L; cuts = []
        while b: cuts.append((prev[b], b)); b = prev[b]
        out += [ix[(w >= u[a]) & (w <= u[b - 1])] for a, b in cuts[::-1]]
    return out


PEN = 110


def phase(d, x):
    """EM over unknown SNP phase. Returns the share of haplotype 1 per sample, one phase for all samples."""
    z = (x - .49 * d) / np.sqrt(d * .25); _, _, vt = np.linalg.svd(z, full_matrices=False); s = z @ vt[0] > 0; h = np.full(J, .5)
    q = np.where(s, .98, .02)
    for _ in range(60):
        odds = ((q[:, None] * x + (1 - q)[:, None] * (d - x * 1)).sum(0) + 1) / d.sum(0)
        h = np.clip(odds, .02, .98); al, be = h * .49 / (h * .49 + (1 - h) * .51), (1 - h) * .49 / ((1 - h) * .49 + h * .51)
        ll = (x * np.log(al / be) + (d - x) * np.log((1 - al) / (1 - be))).sum(1); q = 1 / (1 + np.exp(-np.clip(ll, -50, 50)))
    # unbiased by reference preference: average over both allele orientations
    a1, n1 = (q[:, None] * x).sum(0), (q[:, None] * d).sum(0); a2, n2 = ((1 - q)[:, None] * (d - x)).sum(0), ((1 - q)[:, None] * d).sum(0)
    f = lambda a, n, k: (a / n / k) / (a / n / k + (1 - a / n) / (1 - k))
    return (f(a1, n1, .49) * n1 + f(a2, n2, .51) * n2) / (n1 + n2)


def fit_purity(r, h, w):
    best = []
    for p in np.arange(.15, .96, .01):
        for psi in np.arange(1.4, 6.01, .02):
            a = (h * r * (p * psi + 2 * (1 - p)) - (1 - p)) / p; b = ((1 - h) * r * (p * psi + 2 * (1 - p)) - (1 - p)) / p
            e = np.minimum((a - np.round(a)) ** 2, .04) + np.minimum((b - np.round(b)) ** 2, .04) + (np.minimum(a, b) < -.12) * .1
            best.append(((e * w).sum() / w.sum(), p, psi))
    return best


def main(d, out):
    global SD
    snp = pd.read_csv(f'{d}/het_snps.tsv.gz', sep='\t'); mut = pd.read_csv(f'{d}/somatic_mutations.tsv.gz', sep='\t')
    X = np.stack([snp[f'{s}_alt'] for s in S], 1).astype(float); D = X + np.stack([snp[f'{s}_ref'] for s in S], 1); keep = (D.min(1) > 20)
    snp, X, D = snp[keep].reset_index(drop=True), X[keep], D[keep]; nd = (snp.normal_ref + snp.normal_alt).values; gc = snp.gc.values
    R0 = np.log(D) - np.log(np.maximum(nd, 10))[:, None]; R0 -= np.median(R0, 0); G = np.stack([np.ones_like(gc), gc, gc ** 2], 1); R = R0; seg = None
    for _ in range(4):
        if seg is None: res = R0 - pd.DataFrame(R0).groupby(snp.chrom).transform('mean').values; GG = G - pd.DataFrame(G).groupby(snp.chrom).transform('mean').values
        else:
            lab = np.zeros(len(snp), int)
            for k, i in enumerate(seg): lab[i] = k
            res = R0 - pd.DataFrame(R0).groupby(lab).transform('mean').values; GG = G - pd.DataFrame(G).groupby(lab).transform('mean').values
        beta = np.linalg.lstsq(GG[:, 1:], res, rcond=None)[0]; R = R0 - G[:, 1:] @ beta; R -= R.mean(0); SD = (res - GG[:, 1:] @ beta).std(0)
        seg = segments(snp, R, D, X)
    # copy-ratio in each segment as total reads over GC-expected reads
    eff = np.exp(G[:, 1:] @ beta) * nd[:, None]
    r = np.stack([D[i].sum(0) / eff[i].sum(0) for i in seg]); w = np.array([len(i) for i in seg], float); r /= (r * w[:, None]).sum(0) / w.sum()
    h = np.stack([phase(D[i], X[i]) for i in seg]); say(len(seg), 'segments')
    P, PSI = np.zeros(J), np.zeros(J); CA, CB = np.zeros_like(h), np.zeros_like(h)
    for j in range(J):
        g = sorted(fit_purity(r[:, j], h[:, j], w)); lo = g[0][0]; ok = [x for x in g if x[0] < lo * 1.35 + .0004]
        # lowest-ploidy solution among those that fit about as well as the best
        psi0 = min(x[2] for x in ok); near = [x for x in g if x[2] < psi0 + .5]; pick = near[0]; P[j], PSI[j] = pick[1:]
        if V:
            loc = []
            for x in g:
                if all(abs(x[1] - y[1]) + abs(x[2] - y[2]) > .4 for y in loc): loc.append(x)
                if len(loc) == 4: break
            print(S[j], 'pick', np.round(pick, 4), 'other fits', [tuple(np.round(x, 4)) for x in loc])
        phi = P[j] * PSI[j] + 2 * (1 - P[j]); CA[:, j] = (h[:, j] * r[:, j] * phi - (1 - P[j])) / P[j]; CB[:, j] = ((1 - h[:, j]) * r[:, j] * phi - (1 - P[j])) / P[j]
    if V:
        for k, i in enumerate(seg): print(snp.chrom[i[0]], snp.pos[i[0]] // 10**6, snp.pos[i[-1]] // 10**6, len(i), ' '.join(f'{a:.2f}:{b:.2f}' for a, b in zip(CA[k], CB[k])))
    history(snp, mut, seg, P, CA, CB, out)


def history(snp, mut, seg, P, CA, CB, out):
    A = np.stack([mut[f'{s}_alt'] for s in S], 1).astype(float); N = np.stack([mut[f'{s}_depth'] for s in S], 1).astype(float)
    k = np.zeros(len(mut), int); best = np.full(len(mut), np.inf)
    for i, ix in enumerate(seg):   # segment that holds each mutation, or the nearest one
        lo, hi = snp.pos.values[ix].min(), snp.pos.values[ix].max(); p = mut.pos.values
        dist = np.where(mut.chrom.values == snp.chrom.values[ix[0]], np.maximum(0, np.maximum(lo - p, p - hi)), np.inf); t = dist < best; k[t], best[t] = i, dist[t]
    T = P * (CA + CB)[k] + 2 * (1 - P); scale = P / T   # allele fraction = scale * (mutated copies per tumour cell)
    gene = mut.driver_gene.fillna('').values; drv = {g: i for i, g in enumerate(gene) if g}
    germ = (mut.normal_alt / mut.normal_depth).values > .012; use = ~germ & (gene == '') & (N.min(1) > 30)
    lam = lambda u, sc: np.clip(np.where(u * sc < 1, u * sc, .999) * .49 / (u * sc * .49 + (1 - u * sc) * .51 + 1e-12), 0, .995) * .998 + .001
    U = A / N / .98 / scale
    # clusters, on segments where every sample carries the same whole-number copies, so 1 mutated copy per cell means every cell
    whole = (np.abs(CA - np.round(CA)).max(1) < .13) & (np.abs(CB - np.round(CB)).max(1) < .13) & (np.ptp(np.round(CA), 0).max() >= 0)
    flat = whole & (np.ptp(np.round(CA), 1) == 0) & (np.ptp(np.round(CB), 1) == 0); ci = np.flatnonzero(use & flat[k]); say(len(ci), 'mutations in stable segments')
    a, n, sc = A[ci], N[ci], scale[ci]
    ll1 = lambda m: (a[:, None] * np.log(lam(m[None], sc[:, None])) + (n - a)[:, None] * np.log(1 - lam(m[None], sc[:, None]))).sum(2) / 1.15

    def em(seed):
        rng = np.random.default_rng(seed); mu = np.clip(U[ci][rng.choice(len(ci), 40, replace=False)], 0, 4); pi = np.full(40, 1 / 40)
        for it in range(90):
            L = ll1(mu) + np.log(pi); top = L.max(1, keepdims=True); Q = np.exp(L - top); z = Q.sum(1, keepdims=True); Q /= z; fit = (top + np.log(z)).sum(); m0 = mu
            mu = np.stack([np.clip(((q[:, None] * (a - .001 * n)).sum(0) / (q[:, None] * n * sc * .98).sum(0)), 0, 4) for q in Q.T + 1e-9]); pi = np.maximum(Q.mean(0), 1e-6); pi /= pi.sum()
            if it % 10 == 9 and it < 60:   # join clusters that are the same within error, drop tiny ones
                keep = []
                for c in np.argsort(-pi):
                    if pi[c] * len(ci) >= 12 and all(np.abs(mu[c] - mu[e]).max() > .16 for e in keep): keep.append(c)
                mu, pi = mu[keep], pi[keep] / pi[keep].sum()
            elif it > 60 and np.abs(mu - m0).max() < 1e-4: break
        return fit - len(mu) * (J + 1) / 2 * np.log(len(ci)), mu, pi
    _, mu, pi = max((em(q) for q in range(6)), key=lambda x: x[0])
    size = pi * len(ci)
    if V:
        for c in np.argsort(-size): print('cluster', int(size[c]), np.round(mu[c], 2))
    early = [c for c in range(len(mu)) if mu[c].min() > 1.6]; trunk = [c for c in range(len(mu)) if .85 < mu[c].min() and mu[c].max() < 1.15]
    late = [c for c in range(len(mu)) if mu[c].min() < .1 and size[c] >= 20 and (mu[c].max() > .28)]
    # tree: the parent is the smallest cluster that covers the child everywhere; siblings may not add up to more than the parent
    TOL = .12; late.sort(key=lambda c: -mu[c].sum()); par, room = {}, {c: mu[c].copy() for c in late}; root = np.ones(J)
    for c in late:
        cand = [e for e in late if e in par and (mu[c] <= mu[e] + TOL).all() and (mu[c] <= room[e] + TOL).all()]
        par[c] = min(cand, key=lambda e: mu[e].sum()) if cand else 'trunk'
        if cand: room[par[c]] = room[par[c]] - mu[c]
        else: root = root - mu[c]
    say('left at the root', np.round(root, 2)); alive = {c: mu[c] for c in late}; alive['trunk'] = np.ones(J)
    # drivers: the cluster and the pattern of later copy loss that explain the reads best; a loss needs a copy that really went missing
    names, lost = {}, {}
    lk = lambda i, u: (A[i] * np.log(lam(u, scale[i])) + (N[i] - A[i]) * np.log(1 - lam(u, scale[i]))).sum() / 3
    early_ok = lambda i: np.abs(U[i] - 2).max() < .45
    timing = {}
    for g, i in drv.items():
        if early_ok(i): names[g] = 'trunk'; timing[g] = 'before_doubling'; continue
        opts = []; cn = np.minimum(CA[k[i]] / CA[k[i]].max(), CB[k[i]] / CB[k[i]].max())
        for c, u in alive.items():
            opts.append((lk(i, u), c, ()))
            gone = tuple(j for j in range(J) if '--no-loss' not in sys.argv and u[j] > .5 and U[i, j] < .05 and cn[j] < .7)   # absent although the cluster is there
            if gone: v = u.copy(); v[list(gone)] = 0; opts.append((lk(i, v) - 5, c, gone))
        opts.sort(key=lambda x: -x[0]); names[g] = opts[0][1]; lost[g] = sorted(S[j] for j in opts[0][2])
        timing[g] = 'after_doubling_all_cells' if names[g] == 'trunk' else 'subclonal'; say(g, np.round(U[i], 2), 'margin %.1f' % (opts[0][0] - opts[1][0]), lost[g])
    of = {names[g]: g for g in drv if timing[g] == 'subclonal'}
    def up(c):
        c = par[c]
        while c != 'trunk' and c not in of: c = par[c]
        return of.get(c, 'trunk')
    ans = {'genome_doubling': True if early else False, 'drivers': {}, 'metastases': {}, 'losses': {}, 'purity': dict(zip(S, np.round(P, 2).tolist()))}
    for g in drv: ans['drivers'][g] = {'timing': timing[g], 'parent': up(names[g]) if timing[g] == 'subclonal' else None, 'lost_in': lost.get(g, [])}
    # seeding: give every clone a site so that the fewest moves explain where clones are found; the root is in the primary tumour
    kids = lambda c: [e for e in late if par[e] == c]; site = lambda j: 'primary' if j < 3 else S[j]
    found = {c: {site(j) for j in range(J) if alive[c][j] - sum(alive[e][j] for e in kids(c)) > .12} for c in alive}
    plans = []
    for lab in itertools.product(['primary', *S[3:]], repeat=len(late)):
        at = dict(zip(late, lab)); at['trunk'] = 'primary'
        mv = [(at[par[c]], at[c]) for c in late if at[c] != at[par[c]]] + [(at[c], x) for c in alive for x in found[c] if x != at[c]]; plans.append((len(mv), sorted(mv)))
        plans = [x for x in plans if x[0] == min(plans)[0]] if len(plans) > 2000 else plans
    low = min(plans)[0]; sol = {tuple(m) for n_, m in plans if n_ == low}; say('fewest moves', low, sol)
    for t in S[3:]:
        ans['metastases'][t] = {'founding_clones': sum(b == t for _, b in min(sol)), 'source': '+'.join(sorted({a for a, b in min(sol) if b == t})) if len(sol) == 1 else 'ambiguous'}
    seg_of = lambda c, mb: min(range(len(seg)), key=lambda q: 1e12 if snp.chrom[seg[q][0]] != c else abs(np.median(snp.pos.values[seg[q]]) - mb * 1e6))
    for name, (c, mb) in {'4q': (4, 120), '9p': (9, 24), '13q': (13, 66)}.items():
        q = seg_of(c, mb); a, b = CA[q], CB[q]; ans['losses'][name] = 'independent' if (a < a.max() - .3).any() and (b < b.max() - .3).any() and '--no-phase' not in sys.argv else 'single'
    json.dump(ans, open(out, 'w'), indent=1); say(json.dumps(ans, indent=1))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2])

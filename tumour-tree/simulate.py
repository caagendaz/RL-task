#!/usr/bin/env python3
"""simulate.py <seed> <data_dir> <truth.json>   simulate six tumour samples from one patient whose history is written in HISTORY.

Every clone keeps its real chromosome copies: genome[bin] is a list of [haplotype, set of mutations], so copy number, allele
balance, mutation multiplicity and mutation loss all follow from the same history.
"""
import copy, gzip, json, os, sys
import numpy as np
MB = 1_000_000
LEN = [249, 243, 198, 191, 181, 171, 159, 146, 141, 136, 135, 134, 115, 107, 103, 90, 81, 78, 59, 63, 48, 51]   # GRCh37, Mb
CEN = [125, 93, 91, 50, 48, 61, 60, 46, 49, 40, 54, 36, 18, 18, 19, 37, 24, 17, 26, 28, 13, 15]
GENES = {'APC': (5, 112.17), 'TP53': (17, 7.58), 'KRAS': (12, 25.40), 'PIK3CA': (3, 178.94), 'SMAD4': (18, 48.59), 'ARID1A': (1, 27.09),
         'FBXW7': (4, 153.25), 'PTEN': (10, 89.69), 'NF1': (17, 29.55), 'RB1': (13, 48.94), 'CDKN2A': (9, 21.97), 'ATM': (11, 108.17),
         'BRCA2': (13, 32.91), 'KMT2D': (12, 49.43)}
# branch: (parent, events in order). 'loss 9p A' removes one copy of haplotype A; 'loss 3q @PIK3CA' removes the copy with that mutation.
HISTORY = {
    'MRCA': (None, ['mut 500', 'loss 17p B', 'loss 5q B', 'mut 300', 'driver TP53', 'driver APC', 'driver KRAS', 'loss 18q A', 'gain 7 A',
                    'gain 8q B', 'mut 400', 'double', 'mut 150', 'loss 2q A', 'loss 6q B', 'loss 14 A', 'loss 15 B', 'loss 22 A',
                    'loss 21 B', 'loss 10p B', 'gain 20 A', 'gain 16p B', 'driver SMAD4', 'driver PIK3CA', 'mut 250']),
    'A': ('MRCA', ['mut 120', 'loss 4q A', 'gain 1q B', 'driver ARID1A', 'mut 130']),
    'A1': ('A', ['mut 100', 'loss 16q A', 'driver FBXW7', 'gain 3p B', 'mut 100']),
    'A2': ('A', ['mut 120', 'loss 19p B', 'driver PTEN', 'loss 11p A', 'mut 100']),
    'B': ('MRCA', ['mut 120', 'loss 13q A', 'driver NF1', 'gain 5p A', 'mut 120']),
    'B1': ('B', ['mut 100', 'driver RB1', 'loss 20p B', 'gain 19q A', 'mut 100']),
    'L1': ('A2', ['mut 100', 'driver CDKN2A', 'loss 3q @PIK3CA', 'loss 10q @PTEN', 'loss 9p A', 'loss 13q B', 'gain 8p A', 'mut 160']),
    'L2': ('L1', ['mut 80', 'loss 2p B', 'driver ATM', 'mut 90']),
    'N': ('L2', ['mut 100', 'loss 6p A', 'driver BRCA2', 'mut 100']),
    'K': ('B1', ['mut 110', 'loss 9p B', 'driver KMT2D', 'loss 1p A', 'mut 110']),
}
SAMPLES = {  # purity, sequencing depth, share of each clone among the tumour cells
    'primary_1': (0.62, 140, {'A': 0.25, 'A1': 0.55, 'B': 0.20}),
    'primary_2': (0.46, 150, {'A': 0.20, 'A2': 0.50, 'B': 0.30}),
    'primary_3': (0.71, 130, {'B': 0.35, 'B1': 0.65}),
    'liver': (0.55, 145, {'L1': 0.60, 'L2': 0.40}),
    'lung': (0.33, 160, {'N': 1.0}),
    'node': (0.50, 140, {'K': 0.65, 'A1': 0.35}),
}
FIRST = np.concatenate([[0], np.cumsum(LEN)]); NB = FIRST[-1]


def bins(region):
    arm = region[-1] if region[-1] in 'pq' else ''; c = int(region.rstrip('pq')) - 1
    s, e = {'p': (0, CEN[c]), 'q': (CEN[c], LEN[c]), '': (0, LEN[c])}[arm]
    return range(FIRST[c] + s, FIRST[c] + e)


def play(events, g, muts, rng, branch):
    for ev in events:
        w = ev.split()
        if w[0] == 'double':
            for b in range(NB): g[b] += copy.deepcopy(g[b])
        elif w[0] == 'mut':
            size = np.array([len(x) for x in g], float)
            for b in rng.choice(NB, int(w[1]), p=size / size.sum()): add(g, muts, b, rng.random(), rng, branch, '')
        elif w[0] == 'driver':
            c, mb = GENES[w[1]]; add(g, muts, FIRST[c - 1] + int(mb), mb % 1, rng, branch, w[1])
        else:
            r = bins(w[1]); target = None
            if w[2][0] == '@':   # a whole copy goes: find its haplotype and position from the bin that holds the named mutation
                m = next(i for i, x in enumerate(muts) if x['gene'] == w[2][1:]); b0 = muts[m]['bin']
                target = next(i for i, x in enumerate(g[b0]) if m in x[1])
                assert all(len(g[b]) == len(g[b0]) and g[b][target][0] == g[b0][target][0] for b in r)
            else:   # otherwise a copy that carries no driver, so every seed tells the same story
                named = {i for i, x in enumerate(muts) if x['gene']}; n = min(len(g[b]) for b in r)
                free = [i for i in range(n) if all(g[b][i][0] == w[2] and not g[b][i][1] & named for b in r)]; target = free[0] if free else None
                assert target is not None or w[0] == 'gain', ev
            for b in r:
                k = target if target is not None else next(i for i, x in enumerate(g[b]) if x[0] == w[2])
                if w[0] == 'loss': g[b].pop(k)
                else: g[b].append(copy.deepcopy(g[b][k]))


def add(g, muts, b, frac, rng, branch, gene):
    b = int(b); k = rng.integers(len(g[b])); g[b][k][1].add(len(muts)); muts.append({'bin': b, 'pos': int((b_off(b) + frac) * MB) + 1, 'branch': branch, 'gene': gene})


def b_off(b): return b - FIRST[chrom(b)]
def chrom(b): return int(np.searchsorted(FIRST, b, side='right') - 1)


def main(seed, out, truth):
    rng = np.random.default_rng(seed); os.makedirs(out, exist_ok=True); muts, clone = [], {}
    for name, (par, ev) in HISTORY.items():
        g = copy.deepcopy(clone[par]) if par else [[['A', set()], ['B', set()]] for _ in range(NB)]
        play(ev, g, muts, rng, name); clone[name] = g
    tail = []   # late mutations at low frequency, private to one sample, on one copy
    for s in SAMPLES:
        for _ in range(70):
            cn = clone[next(iter(SAMPLES[s][2]))]; b = int(rng.integers(NB)); f = 0.04 / rng.uniform(0.27, 1)
            tail.append((s, f)); muts.append({'bin': b, 'pos': int((b_off(b) + rng.random()) * MB) + 1, 'branch': 'tail', 'gene': ''})
    ntail = len(muts) - len(tail); M = len(muts)
    # heterozygous SNPs, with the phase left out of the files
    ns = 36000; sb = np.sort(rng.integers(0, NB, ns)); spos = ((sb - FIRST[[chrom(b) for b in sb]] + rng.random(ns)) * MB).astype(int) + 1
    order = np.lexsort((spos, sb)); sb, spos = sb[order], spos[order]; altA = rng.random(ns) < 0.5
    gcb = np.clip(0.41 + 0.05 * np.convolve(rng.normal(size=NB + 8), np.ones(9) / 3, 'valid'), 0.33, 0.6)
    gc = np.clip(gcb[sb] + rng.normal(0, 0.02, ns), 0.28, 0.68)
    cols = {'chrom': [chrom(b) + 1 for b in sb], 'pos': spos, 'gc': np.round(gc, 3)}
    mcols = {}; bias = 0.49
    nb = lambda mu, k=60: rng.poisson(mu * rng.gamma(k, 1 / k, np.shape(mu)))
    for s in ['normal', *SAMPLES]:
        pur, depth, mix = SAMPLES.get(s, (0, 90, {}))
        A = np.zeros(NB); B = np.zeros(NB); mm = np.zeros(M)
        for c, f in mix.items():
            for b, cps in enumerate(clone[c]):
                for h, ms in cps:
                    if h == 'A': A[b] += f
                    else: B[b] += f
                    for m in ms: mm[m] += f
        for i, (ts, f) in enumerate(tail):
            if ts == s: mm[ntail + i] = f
        a, bb = pur * A + 1 - pur, pur * B + 1 - pur; tot = a + bb
        k = rng.normal(0, 1.6 if s != 'normal' else 0.4); eff = lambda x: np.exp(k * (x - 0.41) - 9 * (x - 0.43) ** 2)
        d = nb(depth * tot[sb] / tot.mean() * eff(gc)); fA = a[sb] / tot[sb]; pa = np.where(altA, fA, 1 - fA)
        x = rng.binomial(d, pa * bias / (pa * bias + (1 - pa) * (1 - bias))); cols[f'{s}_ref'], cols[f'{s}_alt'] = d - x, x
        mb = np.array([m['bin'] for m in muts]); drv = np.array([bool(m['gene']) for m in muts])
        d = nb(np.where(drv, 700 if s != 'normal' else 400, depth) * tot[mb] / tot.mean() * eff(gcb[mb]))
        v = pur * mm / tot[mb]; x = rng.binomial(d, np.clip(v * bias / (v * bias + (1 - v) * (1 - bias)), 0, 1) * 0.998 + 0.0008)
        na = 160; da = nb(np.full(na, float(depth))); xa = rng.binomial(da, 0.03 if s != 'normal' else 0.018)   # recurrent artefacts
        mcols[f'{s}_depth'], mcols[f'{s}_alt'] = np.concatenate([d, da]), np.concatenate([x, xa])
    ab = rng.integers(0, NB, 160); ch = np.array([chrom(m['bin']) + 1 for m in muts] + [chrom(b) + 1 for b in ab])
    ps = np.array([m['pos'] for m in muts] + [int((b_off(b) + rng.random()) * MB) + 1 for b in ab]); gn = [m['gene'] for m in muts] + [''] * 160
    seen = sum(mcols[f'{s}_alt'] >= 4 for s in SAMPLES) > 0; o = [i for i in np.lexsort((ps, ch)) if seen[i]]
    with gzip.open(f'{out}/het_snps.tsv.gz', 'wt') as f:
        f.write('\t'.join(cols) + '\n'); f.writelines('\t'.join(map(str, r)) + '\n' for r in zip(*cols.values()))
    with gzip.open(f'{out}/somatic_mutations.tsv.gz', 'wt') as f:
        f.write('\t'.join(['chrom', 'pos', 'driver_gene', *mcols]) + '\n')
        f.writelines('\t'.join(map(str, [ch[i], ps[i], gn[i], *(v[i] for v in mcols.values())])) + '\n' for i in o)
    br = [m['branch'] for m in muts] + ['artefact'] * 160
    json.dump({'branches': {f'{ch[i]}:{ps[i]}': br[i] for i in o}, 'purity': {s: v[0] for s, v in SAMPLES.items()}}, open(truth, 'w'))


if __name__ == '__main__': main(int(sys.argv[1]), sys.argv[2], sys.argv[3])

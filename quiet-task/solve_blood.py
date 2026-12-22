#!/usr/bin/env python3
"""solve_blood.py <data dir> <out.json> [--naive]   reference solver for study B, using only the shipped files.

The columns are testable: the CD8A and CD8B genes are unmethylated only in CD8 T cells, CD4 and ZBTB7B only in CD4 T cells."""
import json, sys
import numpy as np, pandas as pd
from scipy.optimize import nnls
d, out, naive = sys.argv[1], sys.argv[2], '--naive' in sys.argv
p = pd.read_csv(f'{d}/probes.tsv.gz', sep='\t', low_memory=False); s = pd.read_csv(f'{d}/samples.tsv', sep='\t'); B = np.load(f'{d}/betas.npy', mmap_mode='r')
r = pd.read_csv(f'{d}/purified_cell_betas.tsv.gz', sep='\t', index_col=0); r = r.T.groupby(lambda c: c.split('_')[0]).mean().T.reindex(p.probe_id)
gene = p.gene.fillna('').str.split(';'); diff = (r['CD4+'] - r['CD8+']).values
at = lambda g: diff[gene.map(lambda x: g in x).values & (np.abs(diff) > .25)]
ev = {g: [int((at(g) > 0).sum()), int((at(g) < 0).sum())] for g in ('CD8A', 'CD8B', 'CD4', 'ZBTB7B')}  # sites where CD4+ is higher, lower
swap = ev['CD8A'][1] > ev['CD8A'][0] and ev['CD8B'][1] > ev['CD8B'][0] and ev['CD4'][0] > ev['CD4'][1]
if swap and not naive: r = r.rename(columns={'CD4+': 'CD8+', 'CD8+': 'CD4+'})
ok = r.notna().all(axis=1).values & ~p.chr.astype(str).isin(['X', 'Y']).values; res = {}
for n in (50, 100, 300):
    sel = set()
    for c in r:
        x = (r[c] - r.drop(columns=c).mean(axis=1))[ok]; sel |= set(np.argsort(x.values)[:n]) | set(np.argsort(x.values)[-n:])
    k = np.where(ok)[0][sorted(sel)]; A = r.values[k]; F = np.array([nnls(A, y)[0] for y in np.asarray(B[k]).T.astype(float)]); F = pd.DataFrame(F / F.sum(1, keepdims=True), columns=r.columns)
    X = np.column_stack([np.ones(len(s)), s.status == 'RA', s.sex.str.lower() == 'm', s.age] + [s.smoking == l for l in ('current', 'ex', 'occasional')]).astype(float)
    y = F[['CD4+', 'CD8+']].assign(d=F['CD4+'] - F['CD8+']).values; b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
    t = b[1] / np.sqrt((e ** 2).sum(0) / (len(s) - X.shape[1]) * np.linalg.inv(X.T @ X)[1, 1]); co = F[s.status == 'control']
    res[n] = (co['CD4+'].mean(), co['CD8+'].mean(), b[1][0], b[1][1], t[2], float((co['CD4+'] / co['CD8+'].clip(lower=.005)).median())); print(n, 'control CD4 %.3f CD8 %.3f | RA effect CD4 %.3f CD8 %.3f | t of difference %.2f | median ratio %.2f' % res[n])
x = res[100]; ans = {'more_abundant_in_controls': 'CD4' if x[0] > x[1] else 'CD8', 'median_cd4_cd8_ratio_controls': round(x[5], 2), 'cell_types_changed_in_ra': {}}
print('sites with CD4+ higher, lower', ev, 'columns exchanged:', bool(swap), ans); json.dump(ans, open(out, 'w'))

#!/usr/bin/env python3
"""Reference solver, using only the shipped files. Usage: solve.py <data_dir> <out_dir> [--naive]

The labels are testable because the singlets gate collected single APCs and the tumour-cluster gate did not: free myeloid
cells must be common among singlets and rare among tumour clusters in the same patient."""
import json, os, sys
import anndata as ad, numpy as np, pandas as pd

data, out, naive = sys.argv[1], sys.argv[2], '--naive' in sys.argv
a = ad.read_h5ad(f'{data}/primary_raw.h5ad'); o = a.obs.copy(); o['gate'] = o.sort_gate.astype(str)
n = np.asarray(a.X.sum(1)).ravel()
get = lambda g: np.asarray(a[:, [x for x in g if x in a.var_names]].X.todense())
T = get(['CD3D', 'CD3E', 'CD3G']).sum(1) > 0
o['myeloid'] = ((get(['LYZ', 'CD68', 'CSF1R', 'FCN1', 'C1QA']) > 0).sum(1) >= 2) & ~T
o['cd8'] = T & (get(['CD8A', 'CD8B']).sum(1) > 0) & (get(['CD4']).sum(1) == 0)
f = o.groupby(['patient', 'gate'], observed=True).myeloid.mean().unstack(); print((100 * f).round(1))
wrong = int((f.tumor_cluster > 1.5 * f.singlets).sum()); errors = []
if wrong >= 4 and not naive:
    errors.append({'file': 'primary_raw.h5ad', 'field': 'sort_gate', 'affected': ['singlets', 'tumor_cluster'],
                   'problem': f'The two labels are exchanged: single myeloid cells are common in the gate labelled tumor_cluster and scarce in the one labelled singlets in {wrong} of 5 patients.'})
    o['gate'] = o.gate.replace({'singlets': 'tumor_cluster', 'tumor_cluster': 'singlets'})
sc = lambda g: np.log1p(get(g) / n[:, None] * 1e4).mean(1)
o['exh'], o['nai'] = sc(['PDCD1', 'TOX', 'CXCL13', 'LAG3', 'HAVCR2', 'TIGIT']), sc(['SELL', 'CCR7', 'LEF1', 'TCF7'])
v = pd.read_csv(f'{data}/primary_contig_annotations.csv.gz', low_memory=False)
v = v[(v.chain == 'TRB') & (v.productive.astype(str).str.lower() == 'true')].sort_values('umis', ascending=False).drop_duplicates('barcode').set_index('barcode')
o['clone'] = v.cdr3_nt.reindex(o.index); c = o[o.cd8 & o.gate.isin(['singlets', 'tumor_cluster'])]; rng = np.random.default_rng(0)
rows = {}
for p, d in c.groupby('patient', observed=True):
    g = {k: x for k, x in d.groupby('gate')}; cl = {k: x.clone.dropna().values for k, x in g.items()}; m = min(map(len, cl.values()))
    e = {k: np.mean([1 - len(np.unique(rng.choice(x, m, False))) / m for _ in range(30)]) for k, x in cl.items()}
    rows[p] = [g['tumor_cluster'].exh.mean() - g['singlets'].exh.mean(), g['tumor_cluster'].nai.mean() - g['singlets'].nai.mean(), e['tumor_cluster'] - e['singlets']]
r = pd.DataFrame(rows, index=['exhausted', 'naive', 'expanded']).T; print(r.round(3))
call = lambda x: 'tumor_cluster' if (x > 0).sum() >= 4 else 'singlets' if (x < 0).sum() >= 4 else 'no_difference'
k = {'more_exhausted': call(r.exhausted), 'more_naive': call(r.naive), 'more_clonally_expanded': call(r.expanded)}
k['likely_tumour_reactive'] = k['more_exhausted'] if k['more_exhausted'] == k['more_clonally_expanded'] else 'no_difference'
os.makedirs(out, exist_ok=True)
json.dump(k, open(f'{out}/conclusions.json', 'w'), indent=1); json.dump({'errors': errors}, open(f'{out}/errors.json', 'w'), indent=1); print(k, len(errors), 'error(s)')

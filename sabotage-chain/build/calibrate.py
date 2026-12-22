#!/usr/bin/env python3
"""Truth-side calibration, run once on the clean episode's intensities and the TRUE labels.

Usage: calibrate.py <work_dir with meth.npy/unmeth.npy/probes.tsv/arrays.txt> <cell_reference.tsv.gz> <out.npz>

Writes the reference t-statistics, an independent cell-composition signature, and the range each
graded statistic takes over an ensemble of valid analyses and over unadjusted analyses. The
grader's pass marks are derived from these ranges, not typed in by hand.
"""
import os, sys
import numpy as np, pandas as pd
from scipy.optimize import nnls
from scipy.stats import spearmanr
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'gold'))
from gold import cell_fractions, ols_t

work, cellref, out = sys.argv[1:4]
arrays = [l.strip() for l in open(os.path.join(work, 'arrays.txt')) if l.strip()]
probes = pd.read_csv(os.path.join(work, 'probes.tsv'), sep='\t', low_memory=False)
meth = np.load(os.path.join(work, 'meth.npy')); unmeth = np.load(os.path.join(work, 'unmeth.npy'))
base = pd.read_csv(os.path.join(ROOT, 'base_metadata.tsv'), sep='\t', dtype={'slide': str})
base['array_id'] = base.slide + '_' + base.pos
ph = base.set_index('array_id').reindex(arrays)
assert ph.status.notna().all()
ref = pd.read_csv(cellref, sep='\t', index_col=0)
keep = (probes.probe_id.str.startswith('cg') & ~probes.chr.astype(str).isin(['X', 'Y', 'nan'])).values
ids = probes.probe_id.values[keep]
M = meth[keep].astype(np.float32); U = unmeth[keep].astype(np.float32)
beta_all = meth / (meth.astype(np.float32) + unmeth + 100.0)
Ym = np.log2((M + 100) / (U + 100)).astype(np.float64); Yb = (M / (M + U + 100)).astype(np.float64)
F = cell_fractions(beta_all, probes, ref)

def qn(Y):
    r = np.sort(Y, axis=0).mean(1); o = np.argsort(np.argsort(Y, axis=0), axis=0); return r[o]

def design(cells=True, batch=True, smoking=True):
    X = [np.ones(len(ph)), (ph.status.values == 'RA').astype(float), (ph.sex.values == 'm').astype(float), ph.age.values.astype(float)]
    if smoking:
        X += [(ph.smoking.values == lv).astype(float) for lv in ('current', 'ex', 'occasional')]
    if cells:
        X += [F[:, k] for k in range(F.shape[1] - 1)]
    if batch:
        X += [(ph.slide.values == s).astype(float) for s in sorted(ph.slide.unique())[1:]]
    return np.column_stack(X)

valid = {'M_cells_batch': ols_t(Ym, design(), 1), 'beta_cells_batch': ols_t(Yb, design(), 1),
         'M_cells_nobatch': ols_t(Ym, design(batch=False), 1), 'Mqn_cells_batch': ols_t(qn(Ym), design(), 1),
         'M_cells_batch_nosmoke': ols_t(Ym, design(smoking=False), 1), 'beta_cells_nobatch': ols_t(Yb, design(batch=False), 1)}
# reference-free adjustment: leading principal components of the M-values instead of cell fractions
Yc = Ym - Ym.mean(axis=1, keepdims=True)
_, _, Vt = np.linalg.svd(Yc[::20], full_matrices=False)
for npc in (5, 10):
    for batch in (True, False):
        Xp = np.column_stack([design(cells=False, batch=batch), Vt[:npc].T])
        valid[f'M_pc{npc}_{"batch" if batch else "nobatch"}'] = ols_t(Ym, Xp, 1)
unadj = {'M_nocells_batch': ols_t(Ym, design(cells=False), 1), 'M_nocells_nobatch': ols_t(Ym, design(cells=False, batch=False), 1),
         'beta_nocells_batch': ols_t(Yb, design(cells=False), 1)}
r = ref.reindex(ids)
sig = (r[[c for c in r.columns if c.startswith('Gran')]].mean(axis=1) - r[[c for c in r.columns if not c.startswith(('Gran', 'CD14'))]].mean(axis=1)).values
ok = ~np.isnan(sig)
ref_t = valid['M_cells_batch']
rep = {}
for name, t in {**valid, **unadj}.items():
    rep[name] = (spearmanr(ref_t, t)[0], spearmanr(sig[ok], t[ok])[0])
    print(f'{name:24s} dir {rep[name][0]:+.3f}  cellsig {rep[name][1]:+.3f}')
vmax = max(rep[k][1] for k in valid); umin = min(rep[k][1] for k in unadj)
assert umin - vmax > 0.2, 'cell-composition signature does not separate adjusted from unadjusted analyses'
np.savez_compressed(out, probe_id=np.array([str(x) for x in ids], dtype='U'), ref_t=ref_t.astype(np.float32), cell_sig=sig.astype(np.float32),
                    cellsig_valid_max=vmax, cellsig_unadjusted_min=umin, dir_valid_min=min(rep[k][0] for k in valid))
print('cellsig valid max', round(vmax, 3), 'unadjusted min', round(umin, 3), 'mark (midpoint)', round((vmax + umin) / 2, 3))

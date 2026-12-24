"""key.py   the answer key: sites that differ between girls and boys in all ten models tried, and the comparisons with nothing left after adjusting for cell mix. make(data_dir) returns it."""
import numpy as np
from common import *


def make(d):
    S, sites, B, cells, R = load(d); tis = np.array([s['tissue'] for s in S]); grp = np.array([s['group'] for s in S]); chrom = np.array([s['chromosome'] for s in sites]); names = np.array([s['site'] for s in sites])
    lab = babies(B, tis); girl = by_baby(is_girl(B, chrom), lab); assert all(len(set(grp[lab == l])) == 1 and len(set(tis[lab == l])) == (lab == l).sum() for l in set(lab))
    w = tis == 'UC-WBC'; auto = np.isin(chrom, [str(i) for i in range(1, 23)]); b = B[:, w][auto]; M = logit(b); g = grp[w]; P = cell_shares(B[:, w], cells, R)[1][:, :-1]; G = np.stack([g == x for x in np.unique(g)[1:]], 1).astype(float)
    null = {}
    for c, (a, z) in COMPARISONS.items():
        k = np.isin(g, a + z); case = np.isin(g[k], a); null[c] = max(int(test(V[:, k], case, P[k])[0].sum()) for V in (M, b)); assert null[c] <= 5
    chip = np.array([s['array'].split('_')[0] for s in S])[w]; C = np.stack([chip == x for x in np.unique(chip)[1:]], 1).astype(float)
    runs = [test(V, girl[w], cov) for V, cov in ((M, None), (M, P), (M, np.c_[P, G]), (b, None), (b, P), (M, G), (M, C), (M, np.c_[P, C]), (M, np.c_[P, G, C]), (b, np.c_[P, G, C]))]
    core = np.all([r for r, _ in runs], 0) & (abs(runs[4][1]) > .06)
    return {'baby': {s['sample']: int(l) for s, l in zip(S, lab)}, 'girl': {s['sample']: int(x) for s, x in zip(S, girl)}, 'null': sorted(null), 'girls_v_boys': names[auto][core].tolist()}

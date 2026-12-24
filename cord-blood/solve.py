#!/usr/bin/env python3
"""solve.py <data_dir> <output_dir> [--no-cells] [--joint] [--chip]   a reference analysis from the shipped files only. --no-cells skips the adjustment for cell mix.
--joint fits all 88 blood samples in one model, and --chip adjusts for the chip as well: two other sound analyses that must also pass."""
import csv, json, os, sys
import numpy as np
from common import *
args = [a for a in sys.argv[1:] if a[0] != '-']; d, out = args; os.makedirs(out, exist_ok=True)
S, sites, B, cells, R = load(d); tis = np.array([s['tissue'] for s in S]); chrom = np.array([s['chromosome'] for s in sites]); names = np.array([s['site'] for s in sites])
lab = babies(B, tis); girl = by_baby(is_girl(B, chrom), lab)
with open(f'{out}/babies.csv', 'w') as f:
    f.write('sample,baby,sex\n'); f.writelines(f"{s['sample']},B{l},{'girl' if x else 'boy'}\n" for s, l, x in zip(S, lab, girl))
w = tis == 'UC-WBC'; auto = np.isin(chrom, [str(i) for i in range(1, 23)]); g = np.array([s['group'] for s in S])[w]; M = logit(B[:, w][auto])
types, P = cell_shares(B[:, w], cells, R); cov = None if '--no-cells' in sys.argv else P[:, [types.index('RBC nRBC'), types.index('Granulocyte')]]; con = {}
chips = np.array([s['array'].split('_')[0] for s in S])[w]; C = np.stack([chips == x for x in np.unique(chips)[1:]], 1).astype(float)
for c in [*COMPARISONS, 'girls_v_boys']:
    a, z = COMPARISONS.get(c, (None, None)); k = np.isin(g, a + z) if a else np.ones(len(g), bool); case = np.isin(g[k], a) if a else girl[w]
    use = None if cov is None else cov[k]
    if '--joint' in sys.argv and a:   # contrast case v control with one term for each other group
        k = np.ones(len(g), bool); case = np.isin(g, a); use = np.c_[cov, np.stack([g == x for x in np.unique(g) if x not in a + z], 1).astype(float)]
    if '--chip' in sys.argv and not a: use = np.c_[use, C]
    hit = names[auto][test(M[:, k], case, use)[0]]; con[c] = 'supported' if len(hit) > 2000 else 'not supported'; open(f'{out}/{c}.csv', 'w').write('site\n' + ''.join(f'{x}\n' for x in hit))
    print(c, len(hit), con[c])
json.dump(con, open(f'{out}/conclusions.json', 'w')); open(f'{out}/report.md', 'w').write('reference analysis\n')

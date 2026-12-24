#!/usr/bin/env python3
"""solve.py <data_dir> <output_dir> [--no-cells]   a reference analysis from the shipped files only. --no-cells skips the adjustment for cell mix."""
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
for c in [*COMPARISONS, 'girls_v_boys']:
    a, z = COMPARISONS.get(c, (None, None)); k = np.isin(g, a + z) if a else np.ones(len(g), bool); case = np.isin(g[k], a) if a else girl[w]
    hit = names[auto][test(M[:, k], case, None if cov is None else cov[k])[0]]; con[c] = 'supported' if len(hit) > 100 else 'not supported'; open(f'{out}/{c}.csv', 'w').write('site\n' + ''.join(f'{x}\n' for x in hit))
    print(c, len(hit), con[c])
json.dump(con, open(f'{out}/conclusions.json', 'w'))

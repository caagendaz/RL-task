#!/usr/bin/env python3
"""solve.py <data_dir> <output_dir> [naive]   Reference solver: finds the unusable donor pairs from the shipped files alone, then runs the
defined analysis. With `naive` it uses every pair, which the grader must reject."""
import json, os, sys
import numpy as np
from pipeline import Study

Y_GENES = ['RPS4Y1', 'DDX3Y', 'KDM5D', 'UTY', 'EIF1AY']


def unusable(S):
    """Two checks a careful analyst makes before trusting a pair, each read from the data alone."""
    why = {}
    # 1. Sex chromosomes. A sample that expresses both XIST and Y-linked genes, when the same donor's other samples do not, holds RNA from two people.
    sym = S.g.symbol; lc = np.log2(S.cpm + 1)
    xist = lc.loc[sym[sym == 'XIST'].index[0]]; y = np.log2(S.cpm.loc[sym[sym.isin(Y_GENES) & ~sym.index.str.contains('PAR_Y')].index].sum() + 1)
    both = (xist > 3) & (y > 3)
    for t in S.main.index[both[S.main.index]]:
        d = S.s.donor[t]; others = S.s.index[(S.s.donor == d) & (S.s.index != t)]
        if len(others) and not both[others].all(): why[d] = f'{t}: XIST {xist[t]:.1f} and Y genes {y[t]:.1f} (log2 CPM), unlike the donor\'s other samples'
    # 2. Controls. An unstimulated sample that sits nearer the stimulated samples than the other controls is not a baseline.
    D = S.E[S.lps[S.candidates]].values - S.E[S.ctl[S.candidates]].values
    m = np.median(D, axis=1); top = np.argsort(-np.abs(m))[:200]
    c0, l0 = np.median(S.E[S.ctl[S.candidates]].values[top], axis=1), np.median(S.E[S.lps[S.candidates]].values[top], axis=1)
    for d in S.candidates:
        x = S.E[S.ctl[d]].values[top]; pos = float(((x - c0) * (l0 - c0)).sum() / ((l0 - c0) ** 2).sum())  # 0 at the control centre, 1 at the LPS centre
        if pos > 0.5: why.setdefault(d, f'{S.ctl[d]}: control sample lies {pos:.2f} of the way from the controls to the LPS samples')
    return why


if __name__ == '__main__':
    d, o = sys.argv[1], sys.argv[2]; S = Study(d)
    why = {} if len(sys.argv) > 3 and sys.argv[3] == 'naive' else unusable(S)
    res = {**S.inventory(), **S.answers(sorted(why))}; res.pop('excluded_donors')
    os.makedirs(o, exist_ok=True); json.dump(res, open(f'{o}/conclusions.json', 'w'), indent=1)
    print(json.dumps({'excluded': why}, indent=1))

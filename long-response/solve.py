#!/usr/bin/env python3
"""solve.py <data_dir> <output_dir> [naive|trim]   Reference solver: finds the unusable pairs and baseline samples from the shipped files
alone, then runs the defined analysis. `naive` uses every sample. `trim` never looks at the controls: it drops pairs with a response
under half the median and runs the sex check, then takes every remaining CTL sample as baseline. The grader must reject both."""
import json, os, sys
import numpy as np
from pipeline import Study

Y_GENES = ['RPS4Y1', 'DDX3Y', 'KDM5D', 'UTY', 'EIF1AY']


def mixed(S):
    """Sex chromosomes. A sample that expresses both XIST and Y-linked genes, when the same donor's other samples do not, holds RNA from two people."""
    why = {}; sym = S.g.symbol; lc = np.log2(S.cpm + 1)
    xist = lc.loc[sym[sym == 'XIST'].index[0]]; y = np.log2(S.cpm.loc[sym[sym.isin(Y_GENES) & ~sym.index.str.contains('PAR_Y')].index].sum() + 1)
    both = (xist > 3) & (y > 3)
    for t in S.main.index[both[S.main.index]]:
        d = S.s.donor[t]; others = S.s.index[(S.s.donor == d) & (S.s.index != t)]
        if len(others) and not both[others].all(): why[t] = f'XIST {xist[t]:.1f} and Y genes {y[t]:.1f} (log2 CPM), unlike the donor\'s other samples'
    return why


def activated(S):
    """Controls. An unstimulated sample that sits nearer the stimulated samples than the other controls is not a baseline.
    Every CTL sample is checked, with or without an LPS partner."""
    why = {}; D = S.E[S.lps[S.candidates]].values - S.E[S.ctl[S.candidates]].values
    m = np.median(D, axis=1); top = np.argsort(-np.abs(m))[:200]
    c0, l0 = np.median(S.E[S.ctl[S.candidates]].values[top], axis=1), np.median(S.E[S.lps[S.candidates]].values[top], axis=1)
    for t in S.ctl.values:
        x = S.E[t].values[top]; pos = float(((x - c0) * (l0 - c0)).sum() / ((l0 - c0) ** 2).sum())  # 0 at the control centre, 1 at the LPS centre
        if pos > 0.5: why[t] = f'control sample lies {pos:.2f} of the way from the controls to the LPS samples'
    return why


def unusable(S):
    """Returns (donors out of the pairs, donors out of the baseline samples), each with the reason."""
    bad = {**activated(S), **mixed(S)}; donor, trt = S.s.donor, S.s.treatment
    pairs = {donor[t]: f'{t}: {w}' for t, w in bad.items() if donor[t] in S.candidates}
    base = {donor[t]: f'{t}: {w}' for t, w in bad.items() if trt[t] == 'CTL'}
    return pairs, base


def trim(S):
    """The shortcut: no look at the controls themselves."""
    a = S.answers(); D = S.E[S.lps[S.candidates]].values - S.E[S.ctl[S.candidates]].values; m = D.mean(axis=1)
    top = np.argsort(-np.abs(m), kind='stable')[:200]; M = (D[top] * np.sign(m[top])[:, None]).mean(axis=0)
    pairs = {d: 'response under half the median' for d, x in zip(S.candidates, M) if x < a['median_magnitude'] / 2}
    donor, trt = S.s.donor, S.s.treatment; mx = mixed(S)
    pairs.update({donor[t]: w for t, w in mx.items() if donor[t] in S.candidates})
    base = {d: w for d, w in pairs.items() if d not in {donor[t] for t in mx if trt[t] != 'CTL'}}
    return pairs, base


if __name__ == '__main__':
    d, o = sys.argv[1], sys.argv[2]; S = Study(d); mode = sys.argv[3] if len(sys.argv) > 3 else ''
    pairs, base = ({}, {}) if mode == 'naive' else trim(S) if mode == 'trim' else unusable(S)
    res = {**S.inventory(), **S.answers(sorted(pairs), sorted(base))}
    os.makedirs(o, exist_ok=True); json.dump(res, open(f'{o}/conclusions.json', 'w'), indent=1)
    print(json.dumps({'excluded': pairs, 'excluded_baseline': base}, indent=1))

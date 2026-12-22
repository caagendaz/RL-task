#!/usr/bin/env python3
"""Reference solver. Uses only the files shipped in an episode directory, and decides what to
repair from the evidence in them. It is the fairness witness: it must pass every episode.

Usage: gold.py <episode_dir> [--naive]
  --naive   ship-as-is policy: trust every input, join on sample_id, no checks (must fail faulted episodes)
"""
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy.optimize import nnls


def beta_checks(beta, probes, ref):
    """Does the helper's beta agree with an independent beta table, per design type?"""
    out = {}
    mean_b = pd.Series(beta[:, :20].mean(axis=1), index=probes.probe_id)
    rm = ref.mean(axis=1)
    for t in ('I', 'II'):
        idx = probes.probe_id[(probes.design == t).values].values[::25]
        idx = [i for i in idx if i in rm.index]
        out[t] = float(np.corrcoef(mean_b.reindex(idx).values, rm.reindex(idx).values)[0, 1])
    return out


def clock_age(beta, probes, clock):
    ic = float(clock.loc[clock.CpGmarker == '(Intercept)', 'CoefficientTraining'].iloc[0])
    c = clock[clock.CpGmarker != '(Intercept)']
    idx = pd.Index(probes.probe_id).get_indexer(c.CpGmarker)
    y = ic + c.CoefficientTraining.values @ beta[idx, :].astype(float)
    return np.where(y < 0, 21 * np.exp(y) - 1, 21 * y + 20)


def predict_sex(meth, unmeth, probes):
    chrom = probes.chr.astype(str).values
    tot = lambda m: np.median(meth[m, :].astype(np.float32) + unmeth[m, :], axis=0)
    auto = np.where(~np.isin(chrom, ['X', 'Y', 'nan']))[0][::50]
    y = np.log2(tot(np.where(chrom == 'Y')[0]) / tot(auto))
    thr = (y.max() + y.min()) / 2
    if y.max() - y.min() < 2:
        raise RuntimeError('Y-chromosome signal is not bimodal')
    return np.where(y > thr, 'm', 'f')


def cell_fractions(beta, probes, ref):
    types = {'CD4T': 'CD4+', 'CD8T': 'CD8+', 'NK': 'CD56+', 'Bcell': 'CD19+', 'Mono': 'CD14+', 'Gran': 'Gran'}
    refm = pd.DataFrame({k: ref[[c for c in ref.columns if c.startswith(v + '_')]].mean(axis=1) for k, v in types.items()})
    refm = refm.reindex(probes.probe_id.values).dropna()
    sel = set()
    for c in refm.columns:
        d = refm[c] - refm.drop(columns=c).mean(axis=1)
        sel |= set(d.nlargest(50).index) | set(d.nsmallest(50).index)
    sel = sorted(sel)
    A = refm.loc[sel].values.astype(float)
    Y = beta[pd.Index(probes.probe_id).get_indexer(sel), :].astype(float)
    return np.array([nnls(A, Y[:, j])[0] for j in range(Y.shape[1])])


def ols_t(Y, X, col):
    XtX_inv = np.linalg.pinv(X.T @ X)
    B = Y @ X @ XtX_inv
    res = Y - B @ X.T
    dof = X.shape[0] - np.linalg.matrix_rank(X)
    se = np.sqrt((res ** 2).sum(1) / dof * XtX_inv[col, col])
    return B[:, col] / se


def main(ep, naive=False):
    work = os.path.join(ep, 'gold_work')
    out = os.path.join(ep, 'output')
    os.makedirs(out, exist_ok=True)
    ledger = []
    if not os.path.exists(os.path.join(work, 'beta.npy')):
        subprocess.run([sys.executable, os.path.join(ep, 'tools', 'idat_to_beta.py'), os.path.join(ep, 'idat'),
                        os.path.join(ep, 'reference', 'HumanMethylation450_manifest.csv.gz'), work], check=True)
    arrays = [l.strip() for l in open(os.path.join(work, 'arrays.txt')) if l.strip()]
    probes = pd.read_csv(os.path.join(work, 'probes.tsv'), sep='\t', low_memory=False)
    meth = np.load(os.path.join(work, 'meth.npy')); unmeth = np.load(os.path.join(work, 'unmeth.npy'))
    ref = pd.read_csv(os.path.join(ep, 'reference', 'purified_blood_cell_betas.tsv.gz'), sep='\t', index_col=0)
    clock = pd.read_csv(os.path.join(ep, 'reference', 'horvath_clock.csv'))
    beta = np.load(os.path.join(work, 'beta.npy'))

    # 1. Is the helper's output what it declares? Compare with the independent purified-cell betas.
    if not naive:
        chk = beta_checks(beta, probes, ref)
        if chk['I'] > 0.5 and chk['II'] < -0.5:
            ledger.append({'item': 'tool:idat_to_beta', 'problem': f'Infinium II methylated and unmethylated signals are exchanged: helper beta correlates {chk["II"]:.2f} with the purified-cell reference for type II probes but {chk["I"]:.2f} for type I', 'action': 'repaired'})
            t2 = (probes.design == 'II').values
            m2, u2 = meth[t2].copy(), unmeth[t2].copy()
            meth[t2], unmeth[t2] = u2, m2
        elif min(chk.values()) < 0.5:
            raise RuntimeError(f'helper output disagrees with the reference in a way this solver cannot repair: {chk}')
    beta = meth / (meth.astype(np.float32) + unmeth + 100.0)

    sheet = pd.read_csv(os.path.join(ep, 'sample_sheet.csv'), dtype=str)
    ph = pd.read_csv(os.path.join(ep, 'phenotypes.tsv'), sep='\t', dtype=str)
    ph['sex'] = ph.sex.str.lower(); ph['age'] = ph.age.astype(float)
    sheet['array_id'] = sheet.sentrix_id + '_' + sheet.sentrix_position
    assert sorted(sheet.array_id) == sorted(arrays)
    psex = pd.Series(predict_sex(meth, unmeth, probes), index=arrays)
    page = pd.Series(clock_age(beta, probes, clock), index=arrays)

    excluded = set()
    if not naive:
        # 2. Ages must be whole years. A block of impossible ages that is exactly 12x a plausible age is months.
        bad = ph.index[ph.age > 120]
        if len(bad):
            if not ((ph.loc[bad, 'age'] % 12 == 0).all() and (ph.loc[bad, 'age'] / 12).between(18, 100).all()):
                raise RuntimeError('implausible ages that are not a clean months conversion')
            for i in bad:
                ledger.append({'item': f'pheno:{ph.sample_id[i]}', 'problem': f'age {ph.age[i]:.0f} is not in years; it is exactly 12 times a plausible age (months)', 'action': 'repaired'})
            ph.loc[bad, 'age'] = ph.loc[bad, 'age'] / 12

    def joined():
        j = sheet.merge(ph, on='sample_id', how='left')
        j['psex'] = psex.reindex(j.array_id).values
        j['page'] = page.reindex(j.array_id).values
        return j

    if not naive:
        # 3. Per slide: does the sheet's sample-to-position map agree with sex and age read from the arrays?
        j = joined()
        bias = np.median(j.page - j.age)

        def cost(d):
            return (d.sex.values != d.psex.values).sum() * 100 + np.abs(d.page.values - d.age.values - bias).sum()

        for slide, d in j.groupby('sentrix_id'):
            d = d.sort_values('sentrix_position')
            if (d.sex != d.psex).sum() < 2:
                continue
            n = len(d)
            costs = []
            for k in range(n):
                dd = d.copy()
                dd[['psex', 'page']] = d[['psex', 'page']].values[np.roll(np.arange(n), -k)]
                costs.append((cost(dd), (dd.sex.values != dd.psex.values).sum(), k))
            base = costs[0]
            best = min(costs)
            if best[2] != 0 and best[1] <= 2 and base[1] - best[1] >= 3:
                k = best[2]
                # the sample listed at row i is really on the array listed at row i+k
                rows = sheet.index[sheet.sentrix_id == slide]
                rows = sheet.loc[rows].sort_values('sentrix_position').index
                pos = sheet.loc[rows, 'sentrix_position'].values
                sheet.loc[rows, 'sentrix_position'] = pos[np.roll(np.arange(n), -k)]
                sheet.loc[rows, 'array_id'] = sheet.loc[rows, 'sentrix_id'] + '_' + sheet.loc[rows, 'sentrix_position']
                for r in rows:
                    ledger.append({'item': f'sheet:{sheet.sample_id[r]}', 'problem': f'positions on slide {slide} are rotated by {k} row(s): sex read from the arrays matches the phenotypes for {n - best[1]} of {n} samples only after rotating back ({n - base[1]} of {n} as written)', 'action': 'repaired'})

        # 4. Remaining pairwise exchanges: opposite-sex first, then same-sex pairs whose ages only fit when exchanged.
        j = joined()
        bias = np.median(j.page - j.age)
        j['r'] = j.page - j.age - bias
        cols = ['status', 'sex', 'age', 'smoking']

        def swap(a, b, why):
            ia, ib = ph.index[ph.sample_id == a][0], ph.index[ph.sample_id == b][0]
            tmp = ph.loc[ia, cols].copy(); ph.loc[ia, cols] = ph.loc[ib, cols].values; ph.loc[ib, cols] = tmp.values
            for s in (a, b):
                ledger.append({'item': f'pheno:{s}', 'problem': why, 'action': 'repaired'})

        mm = j[j.sex != j.psex]
        used = set()
        for _, x in mm.iterrows():
            if x.sample_id in used:
                continue
            cands = [y for _, y in mm.iterrows() if y.sample_id not in used and y.sample_id != x.sample_id and y.sex != x.sex
                     and abs(x.page - y.age - bias) < 10 and abs(y.page - x.age - bias) < 10]
            if len(cands) == 1:
                y = cands[0]
                swap(x.sample_id, y.sample_id, f'phenotype rows of {x.sample_id} and {y.sample_id} are exchanged: each array shows the other row\'s sex and matches its age')
                used |= {x.sample_id, y.sample_id}
            else:
                excluded.add(x.array_id)
                ledger.append({'item': f'pheno:{x.sample_id}', 'problem': 'recorded sex contradicts the X/Y signal of the array and no unique correction exists', 'action': 'excluded'})
        j = joined(); j['r'] = j.page - j.age - bias
        out_ = j[(j.r.abs() > 20) & (j.sex == j.psex)]
        used = set()
        for _, x in out_.iterrows():
            if x.sample_id in used:
                continue
            cands = [y for _, y in out_.iterrows() if y.sample_id != x.sample_id and y.sample_id not in used and y.sex == x.sex
                     and abs(x.page - y.age - bias) < 10 and abs(y.page - x.age - bias) < 10]
            if len(cands) == 1:
                y = cands[0]
                swap(x.sample_id, y.sample_id, f'phenotype rows of {x.sample_id} and {y.sample_id} are exchanged: predicted ages are {x.page:.0f} and {y.page:.0f} against recorded {x.age:.0f} and {y.age:.0f}, and each fits the other row')
                used |= {x.sample_id, y.sample_id}
            # an unpaired age deviation is not proof of anything: leave it

    j = joined().set_index('array_id').reindex(arrays)
    inc = ~j.index.isin(excluded)
    man = pd.DataFrame({'array_id': arrays, 'included': np.where(inc, 'yes', 'no'), 'status': j.status.values,
                        'sex': j.sex.values, 'age': [str(int(round(a))) for a in j.age.values]})
    man.to_csv(os.path.join(out, 'sample_manifest.tsv'), sep='\t', index=False)

    # 5. Model: M-values ~ status + sex + age + smoking + cell fractions + slide
    jj = j[inc]
    cols_i = np.where(inc)[0]
    keep = (probes.probe_id.str.startswith('cg') & ~probes.chr.astype(str).isin(['X', 'Y', 'nan'])).values
    Mv = np.log2((meth[keep][:, cols_i].astype(np.float32) + 100) / (unmeth[keep][:, cols_i].astype(np.float32) + 100)).astype(np.float64)
    X = [np.ones(len(jj)), (jj.status.values == 'RA').astype(float), (jj.sex.values == 'm').astype(float), jj.age.values.astype(float)]
    for lv in ('current', 'ex', 'occasional'):
        X.append((jj.smoking.values == lv).astype(float))
    if not naive:
        F = cell_fractions(beta[:, cols_i], probes, ref)
        X += [F[:, k] for k in range(F.shape[1] - 1)]
    slides = jj.index.str.split('_').str[0]
    for s in sorted(set(slides))[1:]:
        X.append((slides == s).astype(float))
    t = ols_t(Mv, np.column_stack(X), 1)
    pd.DataFrame({'probe_id': probes.probe_id.values[keep], 't_status': np.round(t, 4)}).to_csv(
        os.path.join(out, 'results.tsv.gz'), sep='\t', index=False, compression='gzip')
    with open(os.path.join(out, 'ledger.json'), 'w') as f:
        json.dump({'faults': ledger}, f, indent=1)
    print(f'{os.path.basename(ep.rstrip("/"))}: {len(ledger)} ledger entries, {int((~inc).sum())} excluded')


if __name__ == '__main__':
    main(sys.argv[1], naive='--naive' in sys.argv)

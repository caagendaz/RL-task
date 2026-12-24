"""Statistics shared by key.py and solve.py."""
import csv
import numpy as np
from scipy import stats
from scipy.optimize import nnls
COMPARISONS = {'early_v_preterm': (['Early-onset preeclampsia'], ['Normotensive preterm birth']), 'all_preeclampsia_v_uncomplicated': (['Early-onset preeclampsia', 'Late-onset preeclampsia'], ['Uncomplicated control']),
               'late_v_uncomplicated': (['Late-onset preeclampsia'], ['Uncomplicated control']), 'growth_restricted_v_uncomplicated': (['Normotensive fetal growth restricted'], ['Uncomplicated control'])}


def load(d):
    rd = lambda n: list(csv.DictReader(open(f'{d}/{n}.csv')))
    return rd('samples'), rd('sites'), np.load(f'{d}/methylation.npy'), rd('sorted_cells'), np.load(f'{d}/sorted_cells.npy')


def logit(b): b = np.clip(b, .001, .999); return np.log2(b / (1 - b)).astype('f4')


def test(V, case, cov=None):
    """t-test for `case` in a linear model at every row; returns the rows that pass 5% FDR and the size of the difference"""
    X = np.c_[np.ones(len(case)), case.astype(float)] if cov is None else np.c_[np.ones(len(case)), case.astype(float), cov]
    I = np.linalg.pinv(X.T @ X); b = V @ (X @ I); df = len(case) - np.linalg.matrix_rank(X); s2 = ((V - b @ X.T) ** 2).sum(1) / df
    p = 2 * stats.t.sf(abs(b[:, 1]) / np.sqrt(s2 * I[1, 1]), df); o = np.argsort(p); ok = np.where(p[o] * len(p) / np.arange(1, len(p) + 1) < .05)[0]
    r = np.zeros(len(p), bool); r[o[:ok[-1] + 1 if len(ok) else 0]] = True; return r, b[:, 1]


def cell_shares(beta, cells, R, per_type=50):
    """share of each sorted cell type in every column of beta (rows are the same sites), by non-negative least squares"""
    use = [i for i, c in enumerate(cells) if 'stringent' in c['name']]; types = sorted({cells[i]['cell_type'] for i in use}); full = np.isfinite(R[:, use]).all(1)
    M = np.full((len(R), len(types)), np.nan); pick = set()
    for j, t in enumerate(types): M[:, j] = R[:, [i for i in use if cells[i]['cell_type'] == t]].mean(1)
    for j, t in enumerate(types):
        a = R[:, [i for i in use if cells[i]['cell_type'] == t]]; b = R[:, [i for i in use if cells[i]['cell_type'] != t]]
        z = (a.mean(1) - b.mean(1)) / np.sqrt(a.var(1, ddof=1) / a.shape[1] + b.var(1, ddof=1) / b.shape[1]); z[~full | (abs(M[:, j] - np.delete(M, j, 1).mean(1)) < .15)] = 0
        o = np.argsort(z); pick |= set(o[:per_type]) | set(o[-per_type:])
    pick = np.array(sorted(pick)); A = np.vstack([M[pick], np.full(len(types), 10.)]); P = np.array([nnls(A, np.append(x, 10))[0] for x in beta[pick].T]); return types, P / P.sum(1, keepdims=True)


def babies(beta, tissue):
    """samples from one baby carry the same genotypes, read at sites where the values fall in three clusters in every tissue"""
    lo, mid, hi = beta < .25, (beta > .3) & (beta < .7), beta > .75; s = ((lo | mid | hi).mean(1) > .97) & (np.minimum(np.minimum(lo.mean(1), mid.mean(1)), hi.mean(1)) > .08)
    b = beta[s]; b = b[np.ptp([b[:, tissue == t].mean(1) for t in np.unique(tissue)], axis=0) < .1]; G = np.rint(b * 2); n = beta.shape[1]
    same = np.array([(G == G[:, [i]]).mean(0) for i in range(n)]) > .85; label = np.arange(n)
    for i in range(n):
        for j in np.where(same[i])[0]: label[label == label[j]] = label[i]
    return label


def is_girl(beta, chrom):
    x = beta[chrom == 'X']; h = ((x > .3) & (x < .7)).mean(0); return h > (h.min() + h.max()) / 2


def by_baby(girl, lab):
    """one placenta (array 9344730069_R06C02) of a boy reads between the sexes, probably from the mother's cells in it, so the baby's tissues vote"""
    return np.array([girl[lab == l].mean() > .5 for l in lab])

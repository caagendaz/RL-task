"""The analysis the task text defines, as one function of the donors left out of the pairs and of the baseline samples.
Used by the reference solver and by the grader."""
import numpy as np, pandas as pd
from scipy import stats

SYMBOLS = {'IL6': 'ENSG00000136244', 'TNF': 'ENSG00000232810', 'IL1B': 'ENSG00000125538'}


def bh(p):
    p = np.asarray(p, float); n = len(p); o = np.argsort(p); q = np.empty(n)
    q[o] = np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1)


class Study:
    def __init__(self, d):
        self.s = pd.read_csv(f'{d}/samples.tsv', sep='\t', dtype=str).set_index('title')
        self.g = pd.read_csv(f'{d}/genes.tsv', sep='\t', dtype=str).set_index('gene_id')
        c = pd.read_csv(f'{d}/gene_coverage.tsv.gz', sep='\t', index_col=0)
        self.cpm = c / c.sum() * 1e6
        main = self.s[self.s.flowcell.isin(list('12345')) & self.s.treatment.isin(['CTL', 'LPS'])]
        self.main = main
        self.expressed = self.cpm.index[(self.cpm[main.index] > 5).mean(axis=1) > 0.5]
        self.E = np.log2(self.cpm.loc[self.expressed] + 1)
        ctl, lps = main[main.treatment == 'CTL'], main[main.treatment == 'LPS']
        assert ctl.donor.is_unique and lps.donor.is_unique
        self.ctl, self.lps = pd.Series(ctl.index, ctl.donor), pd.Series(lps.index, lps.donor)
        self.candidates = sorted(set(self.ctl.index) & set(self.lps.index))
        self.baseline_candidates = sorted(self.ctl.index)
        self.donor = self.s.drop_duplicates('donor').set_index('donor')

    def inventory(self):
        return {'n_samples': len(self.s), 'n_donors': self.s.donor.nunique(), 'n_ctl_lps_samples': len(self.main),
                'n_expressed_genes': len(self.expressed), 'n_candidate_pairs': len(self.candidates),
                'n_candidate_baseline_samples': len(self.baseline_candidates)}

    def answers(self, excluded=(), excluded_baseline=()):
        don = [d for d in self.candidates if d not in set(excluded)]; info = self.donor.loc[don]
        C, L = self.E[self.ctl[don]], self.E[self.lps[don]]; C.columns = L.columns = don
        D = L - C; m = D.mean(axis=1)
        q = bh(stats.ttest_1samp(D.values, 0, axis=1).pvalue)
        sig = self.expressed[np.argsort(-m.abs().values, kind='stable')[:200]]
        M = D.loc[sig].mul(np.sign(m[sig]), axis=0).mean()
        pop, sex = info.population.values, info.sex.values

        def welch(x, a, b):  # two-sided Welch t-test, group a against group b
            return stats.ttest_ind(x[..., a], x[..., b], axis=-1, equal_var=False)

        def side(t, p, a, b): return 'neither' if p >= 0.05 else (a if t > 0 else b)
        tp = welch(M.values, pop == 'Batwa', pop == 'Bakiga'); ts = welch(M.values, sex == 'female', sex == 'male')
        rho = stats.spearmanr(M.values, info.proportion_cd14.astype(float).values)
        out = {
            'pair_donors': don, 'n_pairs': len(don),
            'n_pairs_batwa': int((pop == 'Batwa').sum()), 'n_pairs_bakiga': int((pop == 'Bakiga').sum()),
            'n_pairs_female': int((sex == 'female').sum()), 'n_pairs_male': int((sex == 'male').sum()),
            'n_induced': int(((q < 0.05) & (m > 1)).sum()), 'n_repressed': int(((q < 0.05) & (m < -1)).sum()),
            'top5_induced': list(m.sort_values(ascending=False).index[:5]),
            **{f'lfc_{k}': float(m[self.gid(v)]) for k, v in SYMBOLS.items()},
            'median_magnitude': float(M.median()), 'sd_magnitude': float(M.std(ddof=1)), 'strongest_donor': M.idxmax(),
            'most_variable_gene': D.var(axis=1, ddof=1).idxmax(),
            'magnitude_p_population': float(tp.pvalue), 'stronger_population': side(tp.statistic, tp.pvalue, 'Batwa', 'Bakiga'),
            'n_genes_response_differs_by_population': int((bh(welch(D.values, pop == 'Batwa', pop == 'Bakiga').pvalue) < 0.05).sum()),
            'magnitude_p_sex': float(ts.pvalue), 'stronger_sex': side(ts.statistic, ts.pvalue, 'female', 'male'),
            'magnitude_cd14_rho': float(rho.statistic), 'magnitude_cd14_p': float(rho.pvalue),
        }
        base = [d for d in self.baseline_candidates if d not in set(excluded_baseline)]; info = self.donor.loc[base]
        B = self.E[self.ctl[base]].values; pop, sex = info.population.values, info.sex.values
        bp = welch(B, pop == 'Batwa', pop == 'Bakiga'); bs = welch(B, sex == 'female', sex == 'male')
        ix = {k: list(self.expressed).index(self.gid(v)) for k, v in SYMBOLS.items()}
        chrom = self.g.chromosome[self.expressed].values; sq = bh(bs.pvalue) < 0.05
        out.update({
            'baseline_donors': base, 'n_baseline_samples': len(base),
            'n_baseline_batwa': int((pop == 'Batwa').sum()), 'n_baseline_bakiga': int((pop == 'Bakiga').sum()),
            'n_baseline_genes_differ_by_population': int((bh(bp.pvalue) < 0.05).sum()),
            'baseline_IL6_higher_in': side(bp.statistic[ix['IL6']], bp.pvalue[ix['IL6']], 'Batwa', 'Bakiga'),
            'baseline_TNF_higher_in': side(bp.statistic[ix['TNF']], bp.pvalue[ix['TNF']], 'Batwa', 'Bakiga'),
            'baseline_IL1B_higher_in': side(bp.statistic[ix['IL1B']], bp.pvalue[ix['IL1B']], 'Batwa', 'Bakiga'),
            'n_baseline_sex_genes_autosomal': int((sq & np.isin(chrom, [f'chr{i}' for i in range(1, 23)])).sum()),
            'n_baseline_sex_genes_x': int((sq & (chrom == 'chrX')).sum()),
        })
        return out

    def gid(self, base):
        hit = [i for i in self.expressed if i.split('.')[0] == base]; assert len(hit) == 1; return hit[0]

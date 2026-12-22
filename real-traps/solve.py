#!/usr/bin/env python3
"""solve.py <data_dir> <output_dir> [naive]   Reference solver, using only the shipped files and the libraries the agent has.
With `naive` it runs the obvious analysis of each study instead, which the grader must reject."""
import json, os, sys
import numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
from scipy import stats
from statsmodels.duration.hazard_regression import PHReg
from statsmodels.duration.survfunc import CumIncidenceRight, SurvfuncRight

word = lambda ok: 'supported' if ok else 'not_supported'  # noqa: E731


def study_a(d, naive):
    b = pd.read_csv(f'{d}/study_a/transplants.csv'); T, E = 'days_to_relapse_death_or_last_seen', 'relapsed_or_died'
    out, note = {}, {}
    for key, ev, t in [('chronic_gvhd_lowers_risk', 'chronic_gvhd', 'days_to_chronic_gvhd'), ('platelet_recovery_lowers_risk', 'platelet_recovery', 'days_to_platelet_recovery')]:
        if naive:  # compare patients who ever had the event with those who never did
            r = PHReg(b[T], b[[ev]], status=b[E]).fit()
        else:  # a patient counts as exposed only from the day of the event: split follow-up at that day
            rows = []
            for _, p in b.iterrows():
                if p[ev] == 1 and p[t] < p[T]: rows += [(0, p[t], 0, 0), (p[t], p[T], p[E], 1)]
                else: rows.append((0, p[T], p[E], 0))
            s = pd.DataFrame(rows, columns=['start', 'stop', 'event', 'x'])
            r = PHReg(s['stop'], s[['x']], status=s['event'], entry=s['start']).fit()
        hr, p = float(np.exp(r.params[0])), float(r.pvalues[0]); out[key] = word(p < 0.05 and hr < 1); note[key] = [round(hr, 3), round(p, 5)]
    hi, lo = b[b.disease_group == 3], b[b.disease_group == 2]; two = pd.concat([hi, lo])
    r = PHReg(two[T], (two[['disease_group']] == 3).astype(float), status=two[E]).fit()
    out['high_risk_aml_worse_than_low_risk_aml'] = word(r.pvalues[0] < 0.05 and r.params[0] > 0); note['aml'] = [round(float(np.exp(r.params[0])), 3), float(r.pvalues[0])]
    if naive:  # one minus Kaplan-Meier, with death in remission treated as censoring
        sf = SurvfuncRight(b[T], b['relapsed']); out['relapsed_within_2_years'] = round(float(1 - sf.surv_prob[sf.surv_times <= 730][-1]), 4)
    else:  # cumulative incidence, death in remission as a competing event
        status = np.where(b['relapsed'] == 1, 1, np.where(b[E] == 1, 2, 0)); ci = CumIncidenceRight(b[T], status)
        out['relapsed_within_2_years'] = round(float(ci.cinc[0][ci.times <= 730][-1]), 4)
    return out, note


def study_b(d, naive):
    v = pd.read_csv(f'{d}/study_b/activity.csv'); out = {}
    if naive:
        m = smf.ols('activity ~ dam_injection + pup_injection', v).fit(); p_dam, p_pup = m.pvalues['dam_injection[T.VPA]'], m.pvalues['pup_injection[T.SAL]']
        dam, pup = m.params['dam_injection[T.VPA]'], -m.params['pup_injection[T.SAL]']
    else:  # dams were injected, so litters are the units for VPA; pups were injected within litters, so compare within litters for MPEP
        lit = v.groupby(['litter', 'dam_injection']).activity.mean().reset_index()
        a, c = lit[lit.dam_injection == 'VPA'].activity, lit[lit.dam_injection == 'SAL'].activity
        dam, p_dam = a.mean() - c.mean(), stats.ttest_ind(a, c).pvalue
        w = v.pivot_table(index='litter', columns='pup_injection', values='activity'); diff = w['MPEP'] - w['SAL']
        pup, p_pup = diff.mean(), stats.ttest_1samp(diff, 0).pvalue
    out['prenatal_vpa_lowers_activity'] = word(p_dam < 0.05 and dam < 0); out['mpep_raises_activity'] = word(p_pup < 0.05 and pup > 0)
    return out, {'vpa': [float(dam), float(p_dam)], 'mpep': [float(pup), float(p_pup)]}


def study_c(d, naive):
    s = pd.read_csv(f'{d}/study_c/samples.csv'); x = pd.read_csv(f'{d}/study_c/expression.csv.gz', index_col=0); yr = s.array_processed.str[:4]

    def share(a, b):
        p = stats.ttest_ind(x.loc[:, s['sample'][a]], x.loc[:, s['sample'][b]], axis=1, equal_var=False).pvalue
        return float(sm.stats.multipletests(p, method='fdr_bh')[0].mean())
    all_ = share(s.population == 'CEU', s.population == 'ASN')
    same_year = share((s.population == 'CEU') & (yr == '2005'), (s.population == 'ASN') & (yr == '2005'))
    within_ceu = share((s.population == 'CEU') & (yr == '2002'), (s.population == 'CEU') & (yr == '2003'))
    # population and processing year are almost fully confounded; one population alone differs at a third of genes between years
    return ({'most_genes_differ_between_ceu_and_asn': word((all_ if naive else same_year) > 0.5)},
            {'ceu_vs_asn_all': all_, 'ceu_vs_asn_2005_only': same_year, 'ceu_2002_vs_ceu_2003': within_ceu})


def study_d(d, naive):
    w = pd.read_csv(f'{d}/study_d/survey.csv'); w['dead'] = (w.status_20_years_later == 'Dead').astype(int); w['smoke'] = (w.smoker == 'Yes').astype(int)
    m = smf.logit('dead ~ smoke' if naive else 'dead ~ smoke + age_at_first_survey', w).fit(disp=0)
    return {'smoking_protected_against_death': word(m.pvalues['smoke'] < 0.05 and m.params['smoke'] < 0)}, {'log_odds': float(m.params['smoke']), 'p': float(m.pvalues['smoke'])}


if __name__ == '__main__':
    d, o, naive = sys.argv[1], sys.argv[2], len(sys.argv) > 3 and sys.argv[3] == 'naive'
    res, notes = {}, {}
    for k, f in [('study_a', study_a), ('study_b', study_b), ('study_c', study_c), ('study_d', study_d)]: res[k], notes[k] = f(d, naive)
    os.makedirs(o, exist_ok=True); json.dump(res, open(f'{o}/conclusions.json', 'w'), indent=1); print(json.dumps({'conclusions': res, 'evidence': notes}, indent=1))

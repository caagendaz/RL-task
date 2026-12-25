#!/usr/bin/env python3
"""Reference solution, task 4. Usage: t4_salmon.py <task_dir> <key|naive> > answers.json
'naive' follows the paper text only: the weight test is the usual least-squares F statistic."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy import stats
T, MODE = sys.argv[1], sys.argv[2]; KEY = MODE == "key"
d = pd.read_csv(T + "/data/Morin-Data-2026-10-07.csv"); A = {}
for v, p in [("Ucrit_cm_s", "ucrit"), ("Ucrit_BL_s", "rel"), ("CTmax_C", "ct")]:
    j = d[d.size_group == "Juvenile"][v].dropna(); m = d[d.size_group == "Mature"][v].dropna(); t = stats.ttest_ind(j, m, equal_var=False)
    A.update({p + "_juv": j.mean(), p + "_mat": m.mean(), p + "_t": t.statistic, p + "_df": t.df, p + "_d": (j.mean() - m.mean()) / np.sqrt((j.var() + m.var()) / 2)})
    if p == "ucrit": A["ucrit_juv_se"] = j.sem()
    x = d[[v, "mass_g"]].dropna(); n = len(x); r = smf.ols(f"{v} ~ mass_g", x).fit(); b = r.params["mass_g"]
    A["chi_" + p] = (b / (r.bse["mass_g"] * np.sqrt((n - 2) / n))) ** 2 if KEY else r.fvalue
    A["std_" + p] = b * x.mass_g.std() / x[v].std()
g = d[d.size_group == "Mature"].dropna(subset=["gonadosomatic_index"])
A.update(gsi_male_n=int((g.sex == "m").sum()), gsi_female_mean=g[g.sex == "f"].gonadosomatic_index.mean())
for k in ("ct_d", "std_rel"): A.pop(k)
json.dump({k: float(v) for k, v in A.items()}, sys.stdout, indent=1)

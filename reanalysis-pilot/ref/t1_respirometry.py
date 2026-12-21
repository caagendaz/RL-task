#!/usr/bin/env python3
"""Reference solution, task 1. Usage: t1_respirometry.py <task_dir> <key|naive> > answers.json
'naive' follows the paper text only: no notes.md, nominal vial volumes, no trace exclusions."""
import sys, glob, re, json, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.optimize import least_squares
T, MODE = sys.argv[1], sys.argv[2]; KEY = MODE == "key"; D = T + "/data/"
WELLS = [r + str(c) for r in "ABCD" for c in range(1, 7)]
def read(f):
    L = open(f, encoding="latin1").read().splitlines()
    sdr = [l for l in L[:47] if "SDR Serial" in l][0].split(":")[1].strip(); rows = []
    for l in L[47:]:
        p = [x.strip() for x in l.split(";")]
        if len(p) < 30: continue
        try: t = float(p[1])
        except ValueError: continue
        rows.append([t] + [pd.to_numeric(x, errors="coerce") for x in p[2:26]] + [pd.to_numeric(p[27], errors="coerce")])
    df = pd.DataFrame(rows, columns=["t"] + WELLS + ["Tset"]); m = re.search(r"Exp-(\d)_([\d-]+)_(\w+)_(Test\d+)_(\d+)", f)
    return df, dict(Date_test=m.group(2), Test_number=m.group(4), SDR_number=sdr)
def slopes(exp, keep):
    out = []
    for f in sorted(glob.glob(D + f"raw/Exp-{exp}_*.txt")):
        df, meta = read(f); d = df[keep(df.t)]
        for w in WELLS:
            ok = d[w].notna()
            if ok.sum() < 5: continue
            out.append(dict(meta, Sample=w, slope=np.polyfit(d.t[ok] / 60, d[w][ok], 1)[0], Tset=round(df.Tset.median())))
    return pd.DataFrame(out)
bb = pd.read_csv(D + "info/data_biomass_biovolume.csv")
bv = ((bb.Mass_tube_full_water_mg - bb.Mass_empty_tube_mg) - (bb.Mass_tube_full_water_invertebrate_mg - bb.Mass_empty_tube_mg - bb.Mass_invertebrate_mg)) / 1000
b1, b0 = np.polyfit(bb.Mass_invertebrate_mg, bv, 1)
P0 = 0.2095 * 1.01325e5 * 0.96; R = 8.314; k = 8.62e-5
V2, V4 = (2.8, 4.9) if KEY else (2.0, 4.0)
TEST = ["Date_test", "Test_number", "SDR_number"]
def ols(y, x): return sm.OLS(y, sm.add_constant(x)).fit()
A = {}
# experiment 3
m = slopes(3, lambda t: t >= 60).merge(pd.read_csv(D + "info/template_exp3.csv"), on=["Test_number", "SDR_number", "Sample"])
ctl = m[m.Type_sample == "Control"].groupby(TEST).slope.mean().rename("ctl").reset_index()
m = m[m.Type_sample != "Control"].merge(ctl, on=TEST); m["TK"] = m.Temperature + 273.15
m["I"] = 1e6 * P0 * (V2 * 1e-6 - (b0 + b1 * m.Mass_mg) * 1e-6) * (-(m.slope - m.ctl) / 100) / (R * m.TK)
m = m[m.Dead_after_test == 0]
if KEY: m = m[~((m.Identity == "Acheta_domesticus_I3") & (m.Temperature == 20)) & ~((m.Identity == "Acheta_domesticus_I4") & (m.Temperature == 30))]
m = m[m.I > 0].copy(); m["lI"] = np.log(m.I); m["lM"] = np.log(m.Mass_mg)
r = ols(m.lI, m.lM); n = m[m.Type_sample != "Pomatias elegans"]; r2 = ols(n.lI, n.lM)
m["lc"] = m.lI - r.params.iloc[1] * m.lM; e = ols(m.lc, 1 / (k * m.TK))
A.update(e3_n=len(m), e3_alpha=r.params.iloc[1], e3_alpha_se=r.bse.iloc[1], e3_alpha_t=r.tvalues.iloc[1], e3_r2=r.rsquared,
         e3ns_alpha=r2.params.iloc[1], e3ns_df=int(r2.df_resid), e3ns_r2=r2.rsquared, e3_E=-e.params.iloc[1], e3_E_se=e.bse.iloc[1], e3_E_r2=e.rsquared,
         e3_q10=np.exp(m[m.Temperature == 30].lc).mean() / np.exp(m[m.Temperature == 20].lc).mean())
# experiment 4
m = slopes(4, lambda t: t >= 60).merge(pd.read_csv(D + "info/template_exp4.csv"), on=["SDR_number", "Sample", "Test_number"])
m = m[~m.Type_sample.isin(["NoSensor", "Empty"])]
if KEY:
    bad = {("S-727", w) for w in "A6 B6 B2 D4".split()} | {("S-1326", "D6"), ("S-1326", "D5")}
    m = m[[(a, b) not in bad for a, b in zip(m.SDR_number, m.Sample)]]
ctl = m[m.Type_sample == "Control"].groupby("SDR_number").slope.mean().rename("ctl").reset_index()
m = m[m.Type_sample != "Control"].merge(ctl, on="SDR_number")
m["mass"] = m.Dry_mass_mg / 0.261 if KEY else m.Dry_mass_mg
m["I"] = (V4 * 1e-3 - (b0 + b1 * m.mass) * 1e-3) * (-(m.slope - m.ctl)); m = m[m.I > 0]
r = ols(np.log(m.I), np.log(m.mass)); A.update(e4_alpha=r.params.iloc[1], e4_alpha_se=r.bse.iloc[1], e4_df=int(r.df_resid), e4_r2=r.rsquared)
# experiment 5
m = slopes(5, lambda t: (t > 90) & (t < 120) if KEY else (t >= 90)).merge(pd.read_csv(D + "info/template_exp5.csv"), on=["SDR_number", "Sample", "Test_number"])
m = m[m.Type_sample != "NoSensor"].rename(columns={"Tset": "Temperature"})
ctl = m[m.Type_sample == "Control"].groupby(TEST).slope.mean().rename("ctl").reset_index(); m = m[m.Type_sample != "Control"]
if KEY:
    bad = {(29, "S-715"): "D1 D5", (35, "S-715"): "B1 D5", (35, "S-727"): "B6", (37, "S-715"): "C6", (38, "S-727"): "B5 C5 D4", (39, "S-715"): "C4 D4 C6 D2 B1",
           (39, "S-727"): "C4 B6 C5 D3", (40, "S-715"): "A3 B4 C4 C6 C5 B1", (40, "S-727"): "B2 A3 D3 B6", (41, "S-715"): "A4", (41, "S-727"): "B2"}
    m = m[[w not in bad.get((t, s), "").split() for t, s, w in zip(m.Temperature, m.SDR_number, m.Sample)]]
m = m.merge(ctl, on=TEST); m["TK"] = m.Temperature + 273.15
m["I"] = 1e6 * P0 * (V4 * 1e-6 - (b0 + b1 * m.Mass_mg) * 1e-6) * (-(m.slope - m.ctl) / 100) / (R * m.TK)
m = m.assign(I=np.where(m.I < 0, 0.02, m.I)) if KEY else m[m.I > 0]
a = ols(np.log(m.I), np.log(m.Mass_mg)).params.iloc[1]; m = m.assign(Ic=np.exp(np.log(m.I) - a * np.log(m.Mass_mg)))
def f(p, Tc):
    r_, e_, eh, th = p; TK = Tc + 273.15
    return r_ * np.exp(e_ / k * (1 / 288.15 - 1 / TK)) / (1 + np.exp(eh / k * (1 / (th + 273.15) - 1 / TK)))
best = None; rng = np.random.default_rng(1)
for i in range(300):
    p0 = [rng.uniform(0, 2 * m.Ic.mean()), rng.uniform(0, 3), rng.uniform(0, 20), rng.uniform(25, 45)]
    try: s = least_squares(lambda p: f(p, m.Temperature.values) - m.Ic.values, p0, bounds=([0, 0, 0, 0], [np.inf, 10, 50, 60]))
    except Exception: continue
    if best is None or s.cost < best.cost: best = s
A.update(e5_n=len(m), e5_E=best.x[1])
json.dump({k_: float(v) for k_, v in A.items()}, sys.stdout, indent=1)

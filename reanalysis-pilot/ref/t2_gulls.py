#!/usr/bin/env python3
"""Reference solution, task 2. Usage: t2_gulls.py <task_dir> <key|naive> > answers.json
Assembles the per-egg table in Python and fits the models with t2_gulls_models.R (Rscript on PATH).
'naive' joins the files as they are: no notes.md fixes, no ID or date clean-up."""
import sys, os, json, subprocess, tempfile, numpy as np, pandas as pd
from scipy import stats
T, MODE = sys.argv[1], sys.argv[2]; KEY = MODE == "key"; D = T + "/data/"
rd = lambda f: pd.read_csv(D + f, sep=";", encoding="utf-8-sig")
def hav(lat1, lon1, lat2, lon2):
    p = np.pi / 180; a = np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2
    return 2 * 6378137 * np.arcsin(np.sqrt(a))
strip = (lambda s: s.str.strip()) if KEY else (lambda s: s)
h = rd("testo_assays.csv"); h["egg_ID"] = strip(h.egg_ID); h["Nest_ID"] = h.egg_ID.str.replace(r"_.*", "", regex=True)
f23 = rd("Data FS1_nest_data.csv"); f24 = rd("2024 Data FS2_nest_data.csv")
for f in (f23, f24): f.rename(columns={"Breedtegraad": "LAT", "Lengtegraad": "LON"}, inplace=True); f["Loc"] = f.NestID.str[2:4]
def pins(f):
    c = rd(f); c["lat"] = pd.to_numeric(c.URL.str.extract(r"search/([0-9.-]+),")[0], errors="coerce")
    c["lon"] = pd.to_numeric(c.URL.str.extract(r"search/[0-9.-]+,([0-9.-]+)")[0], errors="coerce"); return c
o23, o24 = pins("Nests Oostende 2023.csv"), pins("Nests Oostende 2024.csv")
z23, z24 = rd("occupied_nests_ZB_23.csv"), rd("occupied_nests_ZB_24.csv")
fz23 = f23[f23.Loc == "ZB"].copy(); fz23["nr"] = fz23.Block_ZB.astype(str)
if KEY:
    man = {"24OO151JVM": (51.2328278561799, 2.931090299889469), "24OO136JVM": (51.232739860545, 2.9312115535033283), "24OO123JVM": (51.23334363239547, 2.9303619637978087),
           "24OO118JVM": (51.23293378190083, 2.930952641784966), "24OO63JVM": (51.23256424748963, 2.9392098731289087), "24OO110JVM": (51.233300374796116, 2.9304569271120955),
           "24OO106JVM": (51.23253061598064, 2.9317888015246374)}
    for k, (a, b) in man.items(): o24.loc[o24.Notitie.str.startswith(k), ["lat", "lon"]] = [a, b]
    for k in ["24OO106JVM", "24OO142JVM", "24OO151JVM"]:
        r = f24[f24.NestID == k].iloc[0]; o24.loc[o24.Notitie.str.startswith(k), ["lat", "lon"]] = [r.LAT, r.LON]
    z23["nr"] = z23.NEST_ID.str.split("_").str[2]
    anb = fz23[fz23.nr.isin(["A2", "A4", "A5", "A6"])][["nr", "LAT", "LON"]]
    z23 = z23.merge(anb, on="nr", how="left", suffixes=("", "_a")); z23["LAT"] = z23.LAT.fillna(z23.LAT_a); z23["LON"] = z23.LON.fillna(z23.LON_a)
res = {}
def cnt(foc, lat, lon):
    ok = lat.notna() & lon.notna()
    for _, r in foc.iterrows():
        res[r.NestID] = np.nan if pd.isna(r.LAT) else max(int((hav(r.LAT, r.LON, lat[ok].values, lon[ok].values) <= 5).sum()) - 1, 0)
cnt(fz23, z23.LAT, z23.LON); cnt(f23[f23.Loc == "OO"], o23.lat, o23.lon); cnt(f24[f24.Loc == "ZB"], z24.LAT, z24.LON); cnt(f24[f24.Loc == "OO"], o24.lat, o24.lon)
h["n5"] = h.Nest_ID.map(res); h["hab"] = np.where(h.location == "OO", "roof", "ground")
diet = rd("Diet data downy feathers 2023 2024.csv")
h["diet"] = h.Nest_ID.map(diet.groupby("Nest_ID").Prop_marine.mean()); h["dn"] = h.Nest_ID.map(diet.groupby("Nest_ID").Metal_ring.nunique())
e23 = rd("Data_FS1_eggs.csv")
for c in ["Egg_Length_mm", "Egg_Width_mm"]: e23[c] = pd.to_numeric(e23[c].astype(str).str.replace(",", "."), errors="coerce")
e23["Egg_Volume"] = 0.476 * e23.Egg_Length_mm * e23.Egg_Width_mm ** 2 / 1000
eg = pd.concat([e23, rd("2024 Data FS2_eggs.csv")]); eg["EggID"] = strip(eg.EggID); eg["NestID"] = strip(eg.NestID)
h = h.merge(eg[["EggID", "Laying_Date"]].rename(columns={"EggID": "egg_ID"}), on="egg_ID", how="left")
ld = h.Laying_Date.str.replace("?", "") if KEY else h.Laying_Date
h["yday"] = pd.to_datetime(ld, format="%d/%m/%Y", errors="coerce").dt.dayofyear
h = h.merge(pd.concat([rd("Pair IDs ZB.csv"), rd("Pair IDs OO.csv")])[["Nest_ID", "Pair_ID"]], on="Nest_ID", how="left")
h["mev"] = h.Nest_ID.map(eg[eg.NestID.isin(h.Nest_ID)].groupby("NestID").Egg_Volume.mean())
A = {}
d = h.dropna(subset=["n5"]); A.update(dens_n_obs=len(d), dens_n_pairs=d.Pair_ID.nunique())
for g in ("roof", "ground"): A[g + "_mean"] = d[d.hab == g].n5.mean(); A[g + "_sd"] = d[d.hab == g].n5.std()
A.update(diet_missing=int(h.diet.isna().sum()), diet_two_chicks=int((h.dn == 2).sum()), diet_min=h.diet.min(), diet_max=h.diet.max(), diet_mean=h.diet.mean(), diet_sd=h.diet.std())
l = h.dropna(subset=["yday"]); A.update(lay_n_obs=len(l), lay_n_pairs=l.Pair_ID.nunique())
g = h[h.hab == "ground"].pivot_table(index="Pair_ID", columns="year", values="pg_mg_testo").dropna(); dd = g[2024] - g[2023]
A.update(paired_abs_t=abs(stats.ttest_rel(g[2024], g[2023]).statistic), paired_sd=dd.std())
with tempfile.TemporaryDirectory() as tmp:
    h.to_csv(tmp + "/eggs.csv", index=False)
    out = subprocess.run(["Rscript", os.path.join(os.path.dirname(os.path.abspath(__file__)), "t2_gulls_models.R"), tmp + "/eggs.csv", D + "Diet data downy feathers 2023 2024.csv", "full" if KEY else "complete"],
                         capture_output=True, text=True, check=True).stdout
A.update(json.loads(out[out.index("{"):]))
json.dump({k: float(v) for k, v in A.items()}, sys.stdout, indent=1)

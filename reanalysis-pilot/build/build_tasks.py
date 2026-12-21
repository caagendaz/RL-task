#!/usr/bin/env python3
"""Assemble the four pilot task folders from the public deposits and paper texts.
Usage: build_tasks.py <deposits_dir> <papers_dir> <out_dir>
Each task folder holds what the agent sees: TASK.md, questions.json, paper_methods.md, notes.md, data/."""
import sys, os, re, shutil, json, glob
ZEN, PAP, OUT = sys.argv[1:4]

def methods(txt, start, end, masks=()):
    L = open(os.path.join(PAP, txt)).read().split("\n")
    s = next(i for i, l in enumerate(L) if l.startswith("## " + start))
    e = next(i for i, l in enumerate(L) if i > s and l.startswith("## " + end))
    t = "\n".join(L[s:e]).replace("\u2009", " ").replace("\u00a0", " ").replace("\u202f", " ")
    for a, b in masks:
        assert a in t, a
        t = t.replace(a, b)
    return t

TASK = """# Reproduce the numbers of a published analysis

You are given the raw data deposit of a published study and the methods text of its paper.
The paper's results are withheld. Reproduce the quantities listed in `questions.json`.

Files here:
- `paper_methods.md`: the methods sections of the paper as plain text. Some values that are
  themselves questions are replaced by `[masked]`. Equations and tables lose their layout in
  plain text; `notes.md` restates the equations that matter.
- `notes.md`: facts from the authors' analysis records that are not in the paper and cannot be
  derived from the data files. Where the notes and the paper differ, follow the notes.
- `data/`: the data files of the authors' public deposit, unchanged, with their README or codebook
  where one exists. The authors' code and outputs are not included.
- `questions.json`: the quantities to report. Each has an `id`, a `question` and a `unit`.

Write `answers.json` in this directory: one JSON object mapping every question id to a number.
Report full precision, not rounded values. Leave out an id only if you cannot compute it.

Scoring: an answer counts if it is within one unit of the last digit the paper reports for that
quantity (counts and degrees of freedom must be exact). Your score is the fraction of questions
answered correctly. You have one attempt, no checker and no network access.
R 4.4 (tidyverse, lme4, lmerTest, car, emmeans, glmmTMB, metafor, minpack.lm, readxl) and
Python 3 (numpy, pandas, scipy, statsmodels, openpyxl) are installed.
"""

def write(tid, meth, notes, qs, copy):
    d = os.path.join(OUT, tid, "task"); shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "data"))
    open(os.path.join(d, "TASK.md"), "w").write(TASK)
    open(os.path.join(d, "paper_methods.md"), "w").write(meth)
    open(os.path.join(d, "notes.md"), "w").write(notes)
    json.dump([dict(id=i, question=q, unit=u) for i, q, u, *_ in qs], open(os.path.join(d, "questions.json"), "w"), indent=1)
    json.dump({i: dict(decimals=dec, exact=ex) for i, q, u, dec, ex in qs}, open(os.path.join(OUT, tid, "spec.json"), "w"), indent=1)
    for src, dst in copy:
        for f in glob.glob(src):
            t = os.path.join(d, "data", dst); os.makedirs(t, exist_ok=True)
            shutil.copy(f, t)

# ---------------------------------------------------------------- T1 respirometry
R = os.path.join(ZEN, "21295638/x/Analyses_exp1_to_5")
m1 = (methods("mouret.txt", "Experimental Design", "Technical Validation Results")
      + "\n\n" + methods("mouret.txt", "Protocol for a Thermal Performance Curve of Respiration", "Results"))
n1 = """# Notes from the authors' analysis records (respirometry)

Files. `data/raw/` holds the instrument exports, one per test and reader, named
`Exp-<experiment>_<date>_<time>_<TestN>_<reader>.txt`. `data/info/template_exp<N>.csv` describes
every well of every test. `data/info/data_biomass_biovolume.csv` is the calibration set for the
biomass-biovolume relationship. `data/README_exp1_to_5.md` is the authors' codebook. Only
experiments 3, 4 and 5 are asked about.

Formulas. The text extraction of the paper flattens its equations. They are:
  I = P0 x V x (-1 x (S - mean control S)) / (R x T), in mol O2 per hour when S is a proportion
  of air saturation per hour; multiply by 1e6 for umol. S in the raw files is in percent.
  ln(I x M^-alpha) = ln(Icor) = -E x (1/(kT)) + ln(I0)
  Q10 = (Icor2 / Icor1)^(10 / (T2 - T1))
  Sharpe-Schoolfield with high-temperature inactivation:
  Icor = Iref x exp(E/k x (1/Tref - 1/T)) / (1 + exp(Eh/k x (1/Th - 1/T)))

Biovolume (Supplementary Appendix 1). Biovolume of each calibration animal in ml is the mass of
water it displaced, in mg, divided by 1000:
(tube full of water - empty tube) - (tube with water and animal - empty tube - animal mass).
Biovolume is then predicted from body mass with an ordinary linear regression of biovolume (ml)
on mass (mg), intercept included, fitted to all 86 calibration animals.

Vial volume V. 2 ml vials hold 2.8 ml and 4 ml vials hold 4.9 ml. These values are used for V.

Slopes. One ordinary least-squares slope of oxygen on time (hours) per well, over the retained
time window. In experiments 3 and 4 the retained window is every reading at 60 min or later. In
experiment 5 it is the readings strictly between 90 and 120 min. The control slope subtracted
from a well is the mean slope of the control wells of the same test and the same reader.

Experiment 3. Two traces were judged inconsistent on visual inspection and removed:
Acheta_domesticus_I3 at 20 C and Acheta_domesticus_I4 at 30 C. Wells with Dead_after_test > 0 are
removed. Q10 uses the arithmetic mean of the mass-corrected rates at each temperature.
The Boltzmann constant is 8.62e-5 eV/K.

Experiment 4. The readers recorded oxygen concentration in mg/l (see the file header), so the
rate is (V in litres - biovolume in litres) x (control-corrected slope) x -1, with no gas-law
conversion. Wet mass is dry mass / 0.261 (Wetzel et al. 2005). Biovolume is predicted from wet
mass, and the allometric model uses log wet mass. Six traces were judged irregular and removed:
reader S-727 wells A6, B6, B2 and D4, and reader S-1326 wells D6 and D5. They are removed before
anything else is computed. Wells marked NoSensor or Empty are not used.

Experiment 5. The test temperature is the set temperature recorded in each raw file. Template
rows marked NoSensor are not used. Thirty traces were judged irregular and removed (control wells
are never in this list):
29 C, S-715: D1 D5. 35 C, S-715: B1 D5. 35 C, S-727: B6. 37 C, S-715: C6.
38 C, S-727: B5 C5 D4. 39 C, S-715: C4 D4 C6 D2 B1. 39 C, S-727: C4 B6 C5 D3.
40 C, S-715: A3 B4 C4 C6 C5 B1. 40 C, S-727: B2 A3 D3 B6. 41 C, S-715: A4. 41 C, S-727: B2.
Negative rates are not removed in this experiment: they are set to 0.02 umol O2 per hour.
Animals found unwell or dead after a test are kept. Rates are mass-corrected with the allometric
exponent estimated from this experiment's own data (log rate on log mass, all retained samples).
The Sharpe-Schoolfield model is fitted by non-linear least squares to the mass-corrected rates
on the natural scale, with temperature in C converted to K and Tref = 15 C.
"""
q1 = [
 ("e3_n", "Experiment 3: number of samples in the final allometric model (all species).", "count", 0, True),
 ("e3_alpha", "Experiment 3: allometric scaling exponent (slope of log rate on log mass), all species.", "", 2, False),
 ("e3_alpha_se", "Experiment 3: standard error of that exponent.", "", 2, False),
 ("e3_alpha_t", "Experiment 3: t statistic of that exponent.", "", 2, False),
 ("e3_r2", "Experiment 3: R-squared of that model.", "", 2, False),
 ("e3ns_alpha", "Experiment 3: allometric exponent with the snails (Pomatias elegans) removed.", "", 2, False),
 ("e3ns_df", "Experiment 3: residual degrees of freedom of the model without snails.", "count", 0, True),
 ("e3ns_r2", "Experiment 3: R-squared of the model without snails.", "", 2, False),
 ("e3_E", "Experiment 3: activation energy E from the Boltzmann-Arrhenius model of mass-corrected rate (all species), as a positive number.", "eV", 2, False),
 ("e3_E_se", "Experiment 3: standard error of E.", "eV", 2, False),
 ("e3_E_r2", "Experiment 3: R-squared of the Boltzmann-Arrhenius model.", "", 2, False),
 ("e3_q10", "Experiment 3: Q10 between 20 and 30 C from the mass-corrected rates.", "", 1, False),
 ("e4_alpha", "Experiment 4: allometric scaling exponent of the amphipods.", "", 2, False),
 ("e4_alpha_se", "Experiment 4: standard error of that exponent.", "", 2, False),
 ("e4_df", "Experiment 4: residual degrees of freedom of that model.", "count", 0, True),
 ("e4_r2", "Experiment 4: R-squared of that model.", "", 2, False),
 ("e5_n", "Experiment 5: number of beetle measurements used to fit the thermal performance curve.", "count", 0, True),
 ("e5_E", "Experiment 5: activation energy E of the fitted Sharpe-Schoolfield model.", "eV", 2, False),
]
write("t1_respirometry", m1, n1, q1, [(R + "/data/*.txt", "raw"), (R + "/info/*.csv", "info"), (R + "/README_exp1_to_5.md", "")])

# ---------------------------------------------------------------- T2 gulls
G = os.path.join(ZEN, "19677789")
m2 = methods("gull.txt", "Materials and Methods", "Results", masks=[
    ("Out of 68 unique pairs sampled in total, 11 breeding pairs were sampled in both years (seven ground‐breeding and four rooftop‐breeding pairs)", "Out of [masked] unique pairs sampled in total, [masked] breeding pairs were sampled in both years"),
    ("(55 of 79 cases)", "([masked] cases)"), ("(ICC = 0.90)", "(ICC = [masked])"),
    ("Diet data were unavailable in four cases.", "Diet data were unavailable in [masked] cases."), ("(n = 7)", "(n = [masked])")])
n2 = """# Notes from the authors' analysis records (herring gull yolk testosterone)

Units of analysis. `testo_assays.csv` has one row per assayed egg; these rows are the
observations of every model. A nest ID is the egg ID up to the underscore. Characters 3-4 of a
nest ID give the site: ZB = Zeebrugge ground colony, OO = Ostend rooftops.

Focal nest coordinates. The position of each studied nest is the latitude (Breedtegraad) and
longitude (Lengtegraad) in the two `*nest_data.csv` files. Ground nest 23ZB19JVM (block A3 in
2023) has no recorded position and gets no density value.

All occupied nests. Zeebrugge: `occupied_nests_ZB_23.csv` and `occupied_nests_ZB_24.csv`. In the
2023 file the ANB nests lack coordinates. A2, A4, A5 and A6 take the coordinates of the studied
nest with the same block code (Block_ZB) in the 2023 nest data; the other ANB nests stay without
coordinates and are left out of the list. Ostend: the two `Nests Oostende`
files, where coordinates are inside the map URL. Seven 2024 Ostend pins have no coordinates in
the URL. Their positions (lat, lon) are:
24OO151JVM 51.2328278561799, 2.931090299889469
24OO136JVM 51.232739860545, 2.9312115535033283
24OO123JVM 51.23334363239547, 2.9303619637978087
24OO118JVM 51.23293378190083, 2.930952641784966
24OO63JVM  51.23256424748963, 2.9392098731289087
24OO110JVM 51.233300374796116, 2.9304569271120955
24OO106JVM 51.23253061598064, 2.9317888015246374
Three 2024 Ostend pins were misplaced on the map: 24OO106JVM, 24OO142JVM and 24OO151JVM. For
these, the pin takes the coordinates of that nest in the 2024 nest data (this overrides the list
above for 24OO106JVM and 24OO151JVM).

Nest density. For each studied nest: the number of pins or nests in that site-year's list of
occupied nests lying within 5 m (haversine distance, Earth radius 6378137 m) of the studied
nest's own position, minus one for the studied nest itself.

Egg volume. The 2023 egg file has no volume column filled in: compute it from length and width
with the formula in the paper. The 2024 file gives volume directly. Mean egg volume of a nest is
the mean over all its measured eggs. Laying date is the laying date of the assayed egg, as day of
year. A laying date written with a question mark is used as written.

Models. Chi-square statistics are Wald chi-square tests from car::Anova on the fitted mixed
model (type III for the models with an interaction, type II for the model of Table 1), with
R's default treatment contrasts. Estimated marginal means are from emmeans. In the Table 1
model each continuous predictor is standardised (mean 0, SD 1) over all eggs that have a value
for it, before rows with missing values are dropped.
"""
q2 = [
 ("dens_n_obs", "Number of observations in the nest-density model.", "count", 0, True),
 ("dens_n_pairs", "Number of unique pairs in the nest-density model.", "count", 0, True),
 ("roof_mean", "Mean number of neighbours within 5 m, rooftop observations.", "nests", 2, False),
 ("roof_sd", "SD of the number of neighbours within 5 m, rooftop observations.", "nests", 2, False),
 ("ground_mean", "Mean number of neighbours within 5 m, ground observations.", "nests", 2, False),
 ("ground_sd", "SD of the number of neighbours within 5 m, ground observations.", "nests", 2, False),
 ("dens_hab_chisq", "Nest-density model: chi-square of the breeding context main effect.", "", 2, False),
 ("icc", "Intraclass correlation of the marine diet proportion among chicks of the same nest (random-intercept model on all diet rows).", "", 2, False),
 ("diet_missing", "Number of assayed eggs with no diet data.", "count", 0, True),
 ("diet_two_chicks", "Number of assayed eggs whose nest has diet data from two chicks.", "count", 0, True),
 ("diet_min", "Lowest per-nest marine diet proportion among assayed eggs.", "proportion", 2, False),
 ("diet_max", "Highest per-nest marine diet proportion among assayed eggs.", "proportion", 2, False),
 ("diet_mean", "Mean per-nest marine diet proportion among assayed eggs.", "proportion", 2, False),
 ("diet_sd", "SD of the per-nest marine diet proportion among assayed eggs.", "proportion", 2, False),
 ("lay_n_obs", "Number of observations in the laying-date model.", "count", 0, True),
 ("lay_n_pairs", "Number of unique pairs in the laying-date model.", "count", 0, True),
 ("testo_int_chisq", "Testosterone model (breeding context x year): chi-square of the interaction.", "", 2, False),
 ("emm_ground_2023", "Estimated marginal mean testosterone, ground 2023.", "pg/mg", 2, False),
 ("emm_roof_2023", "Estimated marginal mean testosterone, rooftop 2023.", "pg/mg", 2, False),
 ("emm_ground_2024", "Estimated marginal mean testosterone, ground 2024.", "pg/mg", 2, False),
 ("emm_roof_2024", "Estimated marginal mean testosterone, rooftop 2024.", "pg/mg", 2, False),
 ("t1_n_obs", "Table 1 model (density, diet, year, egg volume, laying date): number of observations.", "count", 0, True),
 ("t1_density", "Table 1 model: estimate for scaled nest density.", "pg/mg", 2, False),
 ("t1_diet", "Table 1 model: estimate for scaled marine diet proportion.", "pg/mg", 2, False),
 ("t1_year", "Table 1 model: estimate for year 2024 (reference 2023).", "pg/mg", 2, False),
 ("t1_eggvol", "Table 1 model: estimate for scaled mean egg volume.", "pg/mg", 2, False),
 ("t1_laydate", "Table 1 model: estimate for scaled laying date.", "pg/mg", 2, False),
 ("t1_laydate_chisq", "Table 1 model: chi-square for scaled laying date.", "", 2, False),
 ("paired_abs_t", "Ground pairs sampled in both years: absolute value of the paired t statistic for testosterone.", "", 2, False),
 ("paired_sd", "Ground pairs sampled in both years: SD of the within-pair change in testosterone.", "pg/mg", 2, False),
]
write("t2_gulls", m2, n2, q2, [(G + "/*.csv", ""), (G + "/README.md", "")])

# ---------------------------------------------------------------- T3 tribolium
T = glob.glob(os.path.join(ZEN, "21705081/x/*"))[0]
m3 = methods("trib.txt", "Material and methods", "Results and discussion")
n3 = """# Notes from the authors' analysis records (flour beetle heatwaves)

Formulas. The text extraction of the paper flattens its equations. They are:
  Gompertz, log scale: x(t) = a + b x(t-1), with log(K) = a / (1 - b).
  birth rate = (n(t) + d(t) - n(t-1)) / n(t-1)   (equation 2.1)

Data. `population counts.csv` has one row per population and count; `count` 1 to 5 are the
surveys at 0, 1, 3, 5 and 7 months. A population is a treatment x replicate combination.
The `births` column already applies equation 2.1 with negatives set to zero.

Gompertz fits. One ordinary least-squares regression per population of log(live at t) on
log(live at t-1), using consecutive surveys with both counts above zero. a is the intercept and
its sampling variance is its squared standard error. K is analysed on the natural scale:
K = exp(a/(1-b)), with sampling variance from the delta method using the variances and the
covariance of a and b. A population whose sampling variance cannot be estimated is dropped.

Meta-regression. metafor::rma with yi = the estimate, vi = its sampling variance, treatment as
a four-level moderator, REML. The reported chi-square is the likelihood-ratio test of the full
model against the model without the moderator (anova with refit = TRUE, which refits both with
maximum likelihood).

Birth and mortality rates. One linear model per survey, log(rate + 0.001) on treatment; the F
test is the treatment effect. Rates that are missing or not finite are left out.

Fecundity. Rows with missing egg counts are dropped. The chi-square is the type II Wald test
of treatment from car::Anova. For months 1 and 3 the model is glmmTMB with family nbinom2, a
constant zero-inflation term (ziformula = ~1) and a random intercept for the `replicate` column.

Sex ratio. Proportion of females among the 10 beetles sexed per population.
"""
q3 = [("br_F_m%d" % m, "Birth rate at %d month(s) after the heatwave: F statistic of treatment." % m, "", 2, False) for m in (1, 3, 5, 7)] + \
     [("dr_F_m%d" % m, "Mortality rate at %d month(s) after the heatwave: F statistic of treatment." % m, "", 2, False) for m in (1, 3, 5, 7)] + [
 ("br_df2_m5", "Birth rate at 5 months: residual (denominator) degrees of freedom.", "count", 0, True),
 ("dr_df2_m7", "Mortality rate at 7 months: residual (denominator) degrees of freedom.", "count", 0, True),
 ("meta_n_pops", "Number of populations in the meta-regressions.", "count", 0, True),
 ("a_lrt", "Intrinsic growth rate a: likelihood-ratio chi-square of heatwave duration.", "", 2, False),
 ("K_lrt", "Carrying capacity K: likelihood-ratio chi-square of heatwave duration.", "", 2, False),
 ("fec_chisq_m1", "Fecundity at 1 month: chi-square of treatment.", "", 2, False),
 ("fec_chisq_m3", "Fecundity at 3 months: chi-square of treatment.", "", 2, False),
 ("sex_F", "Sex ratio at 3 months: F statistic of treatment.", "", 2, False)]
write("t3_tribolium", m3, n3, q3, [(T + "/*.csv", "")])
os.remove(os.path.join(OUT, "t3_tribolium/task/data/params_error.csv"))  # an output of the authors' code

# ---------------------------------------------------------------- T4 salmon
S = os.path.join(ZEN, "23213643")
m4 = methods("salmon.txt", "Materials and methods", "Results", masks=[("4.16 ± 0.15", "[masked]")])
n4 = """# Notes from the authors' analysis records (pink salmon)

Data. `Morin-Data-2026-10-07.csv` has one row per fish. `size_group` is the life stage. Empty
cells are missing values.

Welch tests compare Juvenile with Mature (difference = Juvenile - Mature) over all fish that have
a value. Cohen's d uses the unpooled form: the difference in means divided by the square root of
the mean of the two group variances.

Body-weight models. Performance metric on body weight in grams (`mass_g`), no random effect,
fitted by maximum likelihood with glmmTMB (Gaussian). The chi-square is the type III Wald test
of the weight slope from car::Anova. The standardised coefficient is the slope after
standardising both variables.
"""
q4 = [
 ("ucrit_juv", "Mean absolute Ucrit, juveniles.", "cm/s", 0, False), ("ucrit_mat", "Mean absolute Ucrit, mature fish.", "cm/s", 0, False),
 ("ucrit_juv_se", "Standard error of the mean absolute Ucrit, juveniles.", "cm/s", 1, False),
 ("ucrit_t", "Welch t statistic, absolute Ucrit.", "", 1, False), ("ucrit_df", "Welch degrees of freedom, absolute Ucrit.", "", 1, False),
 ("ucrit_d", "Cohen's d, absolute Ucrit.", "", 2, False),
 ("rel_juv", "Mean relative Ucrit, juveniles.", "BL/s", 2, False), ("rel_mat", "Mean relative Ucrit, mature fish.", "BL/s", 2, False),
 ("rel_t", "Welch t statistic, relative Ucrit.", "", 1, False), ("rel_df", "Welch degrees of freedom, relative Ucrit.", "", 1, False),
 ("rel_d", "Cohen's d, relative Ucrit.", "", 2, False),
 ("ct_juv", "Mean CTmax, juveniles.", "C", 1, False), ("ct_mat", "Mean CTmax, mature fish.", "C", 1, False),
 ("ct_t", "Welch t statistic, CTmax.", "", 1, False), ("ct_df", "Welch degrees of freedom, CTmax.", "", 1, False),
 ("chi_ucrit", "Body weight vs absolute Ucrit: chi-square of weight.", "", 1, False),
 ("chi_rel", "Body weight vs relative Ucrit: chi-square of weight.", "", 1, False),
 ("chi_ct", "Body weight vs CTmax: chi-square of weight.", "", 1, False),
 ("std_ucrit", "Body weight vs absolute Ucrit: standardised coefficient.", "", 2, False),
 ("std_ct", "Body weight vs CTmax: standardised coefficient.", "", 2, False),
 ("gsi_male_n", "Number of mature males with a gonadosomatic index.", "count", 0, True),
 ("gsi_female_mean", "Mean gonadosomatic index of mature females.", "%", 2, False),
]
write("t4_salmon", m4, n4, q4, [(S + "/*.csv", "")])
for t in sorted(os.listdir(OUT)):
    n = sum(len(f) for _, _, f in os.walk(os.path.join(OUT, t, "task")))
    print(t, "files", n, "questions", len(json.load(open(os.path.join(OUT, t, "task/questions.json")))))

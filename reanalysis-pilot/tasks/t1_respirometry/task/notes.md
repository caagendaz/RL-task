# Notes from the authors' analysis records (respirometry)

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

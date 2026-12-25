# Notes from the authors' analysis records (flour beetle heatwaves)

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

# Models for the task 2 reference solution. Args: assembled egg table, diet file, scaling mode (full|complete).
suppressMessages({library(lme4); library(lmerTest); library(car); library(emmeans)})
a <- commandArgs(TRUE); h <- read.csv(a[1]); h$year <- factor(h$year); h$hab <- factor(h$hab)
m <- lmer(pg_mg_testo ~ hab * year + (1 | Pair_ID), data = h)
e <- as.data.frame(emmeans(m, ~ hab * year)); em <- function(g, y) e$emmean[e$hab == g & e$year == y]
md <- glmer(n5 ~ hab * year + (1 | Pair_ID), data = h, family = poisson)
v <- c("n5", "diet", "mev", "yday"); if (a[3] == "complete") h <- h[complete.cases(h[, v]), ]
for (x in v) h[[paste0("s_", x)]] <- as.numeric(scale(h[[x]]))
m2 <- lmer(pg_mg_testo ~ s_n5 + s_diet + year + s_mev + s_yday + (1 | Pair_ID), data = h); f <- fixef(m2)
d <- read.csv(a[2], sep = ";", fileEncoding = "UTF-8-BOM"); vc <- as.data.frame(VarCorr(lmer(Prop_marine ~ 1 + (1 | Nest_ID), data = d)))
r <- list(testo_int_chisq = Anova(m, type = "III")["hab:year", "Chisq"], emm_ground_2023 = em("ground", 2023), emm_roof_2023 = em("roof", 2023),
          emm_ground_2024 = em("ground", 2024), emm_roof_2024 = em("roof", 2024), dens_hab_chisq = Anova(md, type = "III")["hab", "Chisq"],
          icc = vc$vcov[1] / sum(vc$vcov), t1_n_obs = nobs(m2), t1_density = f[["s_n5"]], t1_diet = f[["s_diet"]], t1_year = f[["year2024"]],
          t1_eggvol = f[["s_mev"]], t1_laydate = f[["s_yday"]], t1_laydate_chisq = Anova(m2, type = "II")["s_yday", "Chisq"])
cat("{", paste(sprintf('"%s": %.10g', names(r), unlist(r)), collapse = ", "), "}\n")

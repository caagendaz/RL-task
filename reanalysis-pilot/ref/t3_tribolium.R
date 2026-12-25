# Reference solution, task 3. Usage: Rscript t3_tribolium.R <task_dir> <key|naive> > answers.json
# 'naive' follows the paper text only: Wald moderator test from the REML fit, K on the log scale,
# fecundity with a random intercept per population.
suppressMessages({library(lme4); library(car); library(metafor); library(glmmTMB); library(dplyr)})
a <- commandArgs(TRUE); D <- paste0(a[1], "/data/"); KEY <- a[2] == "key"; lv <- c("control", "5 day", "10 day", "15 day"); A <- list()
d <- read.csv(paste0(D, "population counts.csv"), strip.white = TRUE); d$ID <- paste(d$treatment, d$replicate, sep = "_"); d$treatment <- factor(d$treatment, levels = lv)
d <- d %>% arrange(ID, count) %>% group_by(ID) %>% mutate(lag = lag(live)) %>% ungroup()
d$br <- d$births / d$lag; d$dr <- d$dead / d$live; mo <- c(`2` = 1, `3` = 3, `4` = 5, `5` = 7)
for (v in c("br", "dr")) for (cn in 2:5) { x <- d[d$count == cn, ]; x$y <- log(x[[v]] + 0.001); x <- x[is.finite(x$y), ]
  an <- Anova(lm(y ~ treatment, data = x), type = 2); A[[sprintf("%s_F_m%d", v, mo[as.character(cn)])]] <- an$`F value`[1]
  if (v == "br" && cn == 4) A$br_df2_m5 <- an$Df[2]; if (v == "dr" && cn == 5) A$dr_df2_m7 <- an$Df[2] }
g <- d %>% filter(!is.na(lag), live > 0, lag > 0)
P <- do.call(rbind, lapply(split(g, g$ID), function(x) { m <- lm(log(live) ~ log(lag), data = x); v <- vcov(m); a <- coef(m)[1]; b <- coef(m)[2]; lK <- a / (1 - b)
  vlK <- (1 / (1 - b))^2 * v[1, 1] + (a / (1 - b)^2)^2 * v[2, 2] + 2 * (1 / (1 - b)) * (a / (1 - b)^2) * v[1, 2]
  data.frame(treatment = x$treatment[1], a = a, va = v[1, 1], lK = lK, vlK = vlK, K = exp(lK), vK = exp(lK)^2 * vlK) }))
P <- P[!is.na(P$va), ]; A$meta_n_pops <- nrow(P)
lrt <- function(y, v) { f <- rma(y, v, mods = ~treatment, data = P, method = "REML"); if (!KEY) return(f$QM); anova(f, rma(y, v, data = P, method = "REML"), refit = TRUE)$LRT }
A$a_lrt <- lrt(P$a, P$va); A$K_lrt <- if (KEY) lrt(P$K, P$vK) else lrt(P$lK, P$vlK)
f <- read.csv(paste0(D, "fecundity.csv"), strip.white = TRUE); f <- f[complete.cases(f), ]; f$treatment <- factor(f$treatment, levels = lv); f$pop <- paste(f$treatment, f$replicate)
for (m in c(1, 3)) { x <- f[f$monthssinceheatwave == m, ]
  fit <- if (KEY) glmmTMB(eggs ~ treatment + (1 | replicate), ziformula = ~1, data = x, family = nbinom2) else glmmTMB(eggs ~ treatment + (1 | pop), data = x, family = nbinom2)
  A[[sprintf("fec_chisq_m%d", m)]] <- Anova(fit, type = 2)$Chisq[1] }
s <- read.csv(paste0(D, "sex ratios.csv"), strip.white = TRUE); s$treatment <- factor(s$treatment, levels = lv)
A$sex_F <- Anova(lm(log(females / (females + males)) ~ treatment, data = s), type = 2)$`F value`[1]
cat("{", paste(sprintf('"%s": %.10g', names(A), unlist(A)), collapse = ", "), "}\n")

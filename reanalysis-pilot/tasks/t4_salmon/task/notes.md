# Notes from the authors' analysis records (pink salmon)

Data. `Morin-Data-2026-10-07.csv` has one row per fish. `size_group` is the life stage. Empty
cells are missing values.

Welch tests compare Juvenile with Mature (difference = Juvenile - Mature) over all fish that have
a value. Cohen's d uses the unpooled form: the difference in means divided by the square root of
the mean of the two group variances.

Body-weight models. Performance metric on body weight in grams (`mass_g`), no random effect,
fitted by maximum likelihood with glmmTMB (Gaussian). The chi-square is the type III Wald test
of the weight slope from car::Anova. The standardised coefficient is the slope after
standardising both variables.

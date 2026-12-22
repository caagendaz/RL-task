# Four studies: analysis task

You are working in `/workspace` on a Linux machine with no network access and about 14 GB of memory. `python3` is installed
with numpy, pandas, scipy, statsmodels, scikit-learn and matplotlib. Nobody is available to answer questions. There are four
independent studies. For each one, decide whether the data support the statements listed for it.

## Study A: bone marrow transplants, in `/workspace/data/study_a/`

137 leukaemia patients received a bone marrow transplant at one of four hospitals and were followed afterwards. Day 0 is the day
of the transplant. `transplants.csv` has one row per patient:

- `disease_group`: 1 acute lymphoblastic leukaemia (ALL), 2 low-risk acute myeloid leukaemia (AML), 3 high-risk AML.
- `days_to_death_or_last_seen` and `died` (1 yes, 0 no).
- `days_to_relapse_death_or_last_seen`, `relapsed` (1 if the leukaemia came back) and `relapsed_or_died` (1 if either happened).
- `days_to_acute_gvhd` and `acute_gvhd`; `days_to_chronic_gvhd` and `chronic_gvhd`; `days_to_platelet_recovery` and
  `platelet_recovery`. GVHD is graft-versus-host disease. Each flag is 1 if the event happened. If it did not, the day column holds
  the day the patient died or was last seen.
- `patient_age`, `donor_age`, `patient_male`, `donor_male`, `patient_cmv_positive`, `donor_cmv_positive` (1 yes, 0 no).
- `days_waited_for_transplant`, `fab_grade_4_or_5_aml` (1 yes), `hospital` (1 to 4) and `methotrexate` (1 if it was given to
  prevent GVHD).

Statements:

- `chronic_gvhd_lowers_risk`: a patient's risk of relapse or death falls once chronic GVHD has developed.
- `platelet_recovery_lowers_risk`: a patient's risk of relapse or death falls once the platelets have recovered.
- `high_risk_aml_worse_than_low_risk_aml`: high-risk AML patients have a higher risk of relapse or death than low-risk AML patients.

Also give `relapsed_within_2_years`: your estimate of the proportion of transplanted patients whose leukaemia comes back within
two years (730 days) of the transplant, as a number between 0 and 1.

## Study B: valproic acid in mice, in `/workspace/data/study_b/`

Six pregnant mice were injected with valproic acid (VPA) or saline (SAL), three each. Their 24 offspring, four from each litter,
were later injected with the drug MPEP or with saline, and their locomotor activity was measured. `activity.csv` has one row per
offspring: `mouse`, `litter`, `dam_injection` (what the mother received), `pup_injection` (what the offspring received), `sex`
and `activity`.

Statements:

- `prenatal_vpa_lowers_activity`: exposure to VPA before birth lowers the offspring's locomotor activity.
- `mpep_raises_activity`: MPEP raises locomotor activity.

## Study C: gene expression in two populations, in `/workspace/data/study_c/`

RNA from lymphoblastoid cell lines of unrelated HapMap individuals was hybridised to Affymetrix Human Genome Focus arrays.

- `expression.csv.gz`: log2 expression after RMA normalisation, 8,793 probe sets by 208 arrays.
- `samples.csv`: for each array, `sample`, `population` (CEU: Utah residents of European ancestry; ASN: Japanese from Tokyo and Han
  Chinese from Beijing; HAN: further Han Chinese from Beijing) and `array_processed`, the date the array was hybridised and scanned.

Statement:

- `most_genes_differ_between_ceu_and_asn`: more than half of the genes on the array are expressed at different levels in the CEU
  and ASN populations.

## Study D: smoking survey, in `/workspace/data/study_d/`

In 1972 to 1974 a survey in Whickham, England, recorded whether each adult smoked. Twenty years later a follow-up recorded who was
still alive. `survey.csv` has the 1,314 women who were current smokers or had never smoked: `woman`, `age_at_first_survey`,
`smoker` (Yes or No) and `status_20_years_later` (Alive or Dead).

Statement:

- `smoking_protected_against_death`: smoking lowered these women's risk of dying in the following 20 years.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: one object with a key for each study (`study_a` to `study_d`). Under it, give each statement the value
   `supported` or `not_supported`. A statement is `supported` if an analysis suited to how the study was run gives evidence for
   it at the 5% level, and `not_supported` otherwise. `relapsed_within_2_years` is a number. For example:
   `{"study_b": {"prenatal_vpa_lowers_activity": "supported", "mpep_raises_activity": "not_supported"}, ...}`.
2. `report.md`: up to a page on the analysis you chose for each statement, the numbers behind each answer, and how sure you are.

---
title: "README_exp1_to_5"
author: "Nicolas Mouret and Elvire Bestion"
date: "2026-08-12"
output: 
  md_document:
    variant: gfm
    toc: true
    preserve_yaml: true
  html_document:
    toc: true
    toc_float: true
  word_document: default
knit: (function(inputFile, encoding) {
  rmarkdown::render(inputFile, encoding = encoding, output_format = "all") })
---

- [1. General Information](#general-information)
  - [1.1. Title of Dataset](#title-of-dataset)
  - [1.2. Author information](#author-information)
  - [1.3. Abstract](#abstract)
  - [1.4. Keywords](#keywords)
  - [1.5. Date of data collection](#date-of-data-collection)
  - [1.6. Taxon or species from which data was
    collected](#taxon-or-species-from-which-data-was-collected)
- [2. Sharing and access information](#sharing-and-access-information)
  - [2.1. Licenses and restrictions placed on the
    data](#licenses-and-restrictions-placed-on-the-data)
  - [2.2. Links to publications that cite or use the
    data](#links-to-publications-that-cite-or-use-the-data)
  - [2.3. Links to other publicly accessible locations of the
    data](#links-to-other-publicly-accessible-locations-of-the-data)
  - [2.4. Was data derived from another
    source?](#was-data-derived-from-another-source)
  - [2.5. Recommended citation for this
    dataset](#recommended-citation-for-this-dataset)
- [3. Data and file overview](#data-and-file-overview)
  - [3.1. Directory structure](#directory-structure)
  - [3.2. Description of directories](#description-of-directories)
  - [3.3. Description of primary data
    files](#description-of-primary-data-files)
  - [3.4. Description of the files in the code
    folder](#description-of-the-files-in-the-code-folder)
  - [3.5. Description of the files in the info
    folder](#description-of-the-files-in-the-info-folder)
  - [3.6. Description of files in the interm and output folders derived
    using
    R](#description-of-files-in-the-interm-and-output-folders-derived-using-r)
  - [3.7. Description of other files](#description-of-other-files)
- [4. Methodological information](#methodological-information)
  - [4.1. Description of methods used for collection of
    data](#description-of-methods-used-for-collection-of-data)
  - [4.2. Instrument- or software-specific information needed to
    interpret the
    data](#instrument--or-software-specific-information-needed-to-interpret-the-data)
  - [4.3. People involved with sample collection, processing, analysis
    and/or
    submission](#people-involved-with-sample-collection-processing-analysis-andor-submission)
- [5. Data-specific information](#data-specific-information)
  - [5.1. Codebook for the raw datasets](#codebook-for-the-raw-datasets)
  - [5.2. Codebook for the data_biomass_biovolume
    dataset](#codebook-for-the-data_biomass_biovolume-dataset)
  - [5.3. Codebook for the template_exp1
    dataset](#codebook-for-the-template_exp1-dataset)
  - [5.4. Codebook for the template_exp2
    dataset](#codebook-for-the-template_exp2-dataset)
  - [5.5. Codebook for the template_exp3
    dataset](#codebook-for-the-template_exp3-dataset)
  - [5.6. Codebook for the template_exp4
    dataset](#codebook-for-the-template_exp4-dataset)
  - [5.7. Codebook for the template_exp5
    dataset](#codebook-for-the-template_exp5-dataset)

# 1. General Information

## 1.1. Title of Dataset

**Mouret, N., Kouyoumdjian, L., Chabaud, C., Stanislawek, M., Couranjou,
E., Molina-Vila, P.& Bestion, E. (2026).Data and code for: “Application
of a high-throughput respirometry technique for assessing respiratory
metabolism of terrestrial and aquatic invertebrates”. Journal of Insect
Science, Zenodo, <doi:10.5281/zenodo.21295638>**

## 1.2. Author information

**First author information**

- Name: Nicolas Mouret
- Orcid: [0009-0005-7764-0158](https://orcid.org/0009-0005-7764-0158)
- Institution: Station d’Ecologie Théorique et Expérimentale, CNRS, UAR
  2029
- Address: 2 route du CNRS, 09200 Moulis, France
- Email: <nicolas.mouret@utoulouse.fr>

**Last author information**

- Name: Elvire Bestion
- Orcid: [0000-0001-5622-7907](https://orcid.org/0000-0001-5622-7907)
- Institution: Station d’Ecologie Théorique et Expérimentale, CNRS, UAR
  2029
- Address: 2 route du CNRS, 09200 Moulis, France
- Email: <elvire.bestion@sete.cnrs.fr>

## 1.3. Abstract

Respiratory metabolism is one of the key ecological traits of organisms.
As such, it is studied by ecologists from a wide range of disciplines,
from macroecological studies to evolutionary biology, with the global
changes context making the need for its understanding more pressing.
Unfortunately, properly measuring respiration is a time- and
cost-intensive endeavour, and gathering large datasets can be
prohibitive due to the difficulty of measuring it. Here, we describe a
fluorescence-based high-throughput closed-system respirometry technique
for terrestrial and aquatic invertebrates, able to measure respiration
for up to 240 channels in parallel in vials of 2 or 4 ml. We used a
set-up originally designed to continuously measure oxygen in laboratory
cell cultures in liquid medium to measure arthropod respiration. Through
a series of experiments, we demonstrate the reliability of the system to
measure respiration of arthropods. Even very small arthropods were able
to be measured, although Drosophila had to be measured in groups of two
to four. Further, the system’s modularity makes it particularly fit for
assessing full thermal performance curves of respiratory metabolism in a
small amount of time. We provide helpful guidelines and R scripts to
make use of this system to create thermal performance curves of insect
metabolism.

## 1.4. Keywords

standard metabolic rate, closed respirometry, oxygen consumption,
indirect calorimetry, thermal performance curve, insects

## 1.5. Date of data collection

July 2022 to July 2026

## 1.6. Taxon or species from which data was collected

firebugs *Pyrroccoris apterus*, wolf spiders *Pardosa sp*, ants
*Iberoformica subrufa*, woodlice *Armadillidium vulgare*, snails
*Pomatias elegans*, crickets *Acheta domesticus*, fruit flies
*Drosophila melanogaster* ,amphipods *Echinogammarus sp*, snout beetles
*Otiorhynchus pyrenaeus*.

# 2. Sharing and access information

## 2.1. Licenses and restrictions placed on the data

The data from experiment 1 to 5 and associated code is usable under
Creative Commons Attribution 4.0 International licence but we would
appreciate if we were contacted prior to meaningful use, and this
dataset and the matching paper cited if appropriate.

## 2.2. Links to publications that cite or use the data

This dataset corresponds to the data used in: **Mouret N., Kouyoumdjian
L., Chabaud C., Stanislawek M., Couranjou E., Molina-Vila P. & Bestion
E. (2026) Application of a high-throughput respirometry technique for
assessing respiratory metabolism of terrestrial and aquatic
invertebrates. Journal of Insect Science, 26 (4), ieag076. doi:
10.1093/jisesa/ieag076**

## 2.3. Links to other publicly accessible locations of the data

The data can be found on Zenodo at <doi:10.5281/zenodo.21295638>

## 2.4. Was data derived from another source?

No.

## 2.5. Recommended citation for this dataset

**Mouret, N., Kouyoumdjian, L., Chabaud, C., Stanislawek, M., Couranjou,
E., Molina-Vila, P.& Bestion, E. (2026). Data and code for: “Application
of a high-throughput respirometry technique for assessing respiratory
metabolism of terrestrial and aquatic invertebrates”. Journal of Insect
Science, Zenodo, <doi:10.5281/zenodo.21295638>**

# 3. Data and file overview

## 3.1. Directory structure

        .
        |- code
        | |- 0.0_function_extract.R
        | |- 0.1_biomass_biovolume_relationship.R
        | |- 1.0_analysis_exp1.R   
        | |- 2.0_analysis_exp2.R   
        | |- 3.0_analysis_exp3.R  
        | |- 4.0_analysis_exp4.R 
        | |- 5.0_analysis_exp5.R  
        | |- 5.1_analysis_exp5_varying_acclimation_time.R 
        |- data 
        | |- Exp-1_2024-07-08_11h21_Test1_715.txt
        | |- Exp-1_2024-07-08_11h21_Test1_727.txt
        | |- Exp-2_2024-07-09_09h34_Test1_715.txt
        | |- ...  
        | |- Exp-5_2022-07-28_13h25_Test11_727.txt 
        |- info
        | |- data_biomass_biovolume.csv 
        | |- template_exp1.csv 
        | |- template_exp2.csv 
        | |- template_exp3.csv
        | |- template_exp4.csv
        | |- template_exp5.csv  
        |- interm
        | |- ... 
        |- output 
        | |- ...  
        |- analysis.Rproj  
        |- README_exp1_to_5.docx 
        |- README_exp1_to_5.html 
        |- README_exp1_to_5.md
        |- README_exp1_to_5.Rmd 
        |- renv.lock 

## 3.2. Description of directories

| Name | Description |
|:---|:---|
| code | Directory for code for analyses in this study |
| data | Directory for datasets extracted from the Presens and used in this study |
| data | Directory for templates files containing the information about each sample in each experiment |
| interm | Directory for saving intermediate steps from R script |
| output | Directory for saving figures and tables resulting from the analysis found in the main article and supplementary data |

## 3.3. Description of primary data files

The raw data files are in the /data folder, they correspond to .txt
files saved from the Presens software Files are titled in the form
ExperimentNumber_YYYY-MM-DD_HHhMM_TestNumber_SDRNumber.txt 44 files are
present in the /data folder,

- 2 for experiment 1 (test 1 for the two SDR, SDR 715 and 727)
- 12 for experiment 2 (test 1 to 6 for the two SDR)
- 4 for experiment 3 (test 1 and 2 for the two SDR)
- 2 for experiment 4 (test 1 for the two SDR)
- 22 for experiment 5 (test 1 to 11 for the two SDR)

The first 47 lines of each file contain information about the
measurement name, start and end dates and times, SDR serial numbers,
parameters, firmware numbers and calibration information for the vials.
Then, the next lines present the raw data as a semi-column separated
table, with columns for Date/Time, Time/Min, and then values of oxygen
at each sampling time for samples A1 to D6, plus set Temperature, and
internal temperature.

## 3.4. Description of the files in the code folder

| Name | Description |
|:---|:---|
| 0.0_function_extract.R | file with functions that are called in the other scripts (1_analysis_exp1 .R to 5_analysis_exp5.R) |
| 0.1_function_extract.R | file with the analysis of the biomass-biovolume relationship to be used to calibrate biomass-biovolume relationships for experiments 1 to 5 |
| 1.0_analysis_exp1.R | analysis for the experiment 1: long-term stability of measurements of cricket respiration over 5 hours |
| 2.0_analysis_exp2.R | analysis for the experiment 2: repeatability of respiratory metabolism of firebugs over 6 sessions over 3 days of experiment |
| 3.0_analysis_exp3.R | analysis for the experiment 3: mass-temperature-respiratory metabolism relationship across several terrestrial arthropod species |
| 4.0_analysis_exp4.R | analysis for the experiment 4: mass-respiratory metabolism relationship in amphipods |
| 5.0_analysis_exp5.R | analysis for the experiment 5: thermal performance curve of respiratory metabolism of snout beetles |
| 5.1_analysis_exp5_varying_acclimation_time.R | analysis for the experiment 5: thermal performance curve of respiratory metabolism of snout beetles with varying the acclimation time |

## 3.5. Description of the files in the info folder

| Name | Description |
|:---|:---|
| data_biomass_biovolume.csv | dataset of 86 individuals of 10 species of arthropods measuring both biomass and biovolume to calibrate biomass-biovolume relationships for experiments 1 to 5 |
| template_exp1.csv | template file containing the information about each sample in experiment 1 |
| template_exp2.csv | template file containing the information about each sample in experiment 2 |
| template_exp3.csv | template file containing the information about each sample in experiment 3 |
| template_exp4.csv | template file containing the information about each sample in experiment 4 |
| template_exp5.csv | template file containing the information about each sample in experiment 5 |

## 3.6. Description of files in the interm and output folders derived using R

The project leads to the creation of intermediate figures from the R
script that are stored in the /interm folder and of figures and tables
resulting from the analysis found in the main article and supplementary
data that are stored in the /output folder.

**Objects in the /interm folder**

Once the scripts are run, the interm folder should be populated by these
objects:

| Name | Description |
|:---|:---|
| plot_biomass_biovolume.png | a figure corresponding to the relationship between biomass and biovolume for calibration |
| plot_exp1_oxy_slope_window_cor_control.png | a figure corresponding to the slope of corrected air saturation values (correction for slopes of the control) as function of time for experiment 1 |
| plot_exp1_oxy_slope_window_cor_temp.png | a figure corresponding to the slope of corrected air saturation values (correction for slopes of the temperature variation) as function of time for experiment 1 |
| plot_exp1_oxy_slope_window_raw.png | a figure corresponding to the slope of raw air saturation values as function of time for experiment 1 |
| plot_exp1_oxy_slope_window_raw_cut.png | a figure corresponding to the slope of raw air saturation values as function of time cutting the first hour or data for experiment 1 |
| plot_exp1_oxy_time.png | a figure corresponding to the raw air saturation values as function of time for experiment 1 |
| plot_exp1_temp_time.png | a figure corresponding to the raw temperature values as function of time for experiment 1 |
| plot_exp2_mass_respiration.png | a figure corresponding to the mass-respiration relationship on log-log scale in experiment 2 |
| plot_exp2_oxy_time.png | a figure corresponding to the raw air saturation values as function of time for each test of experiment 2 |
| plot_exp2_oxy_time_post_acclim.png | a figure corresponding to the raw air saturation values as function of time and removing the acclimation period for each test of experiment 2 |
| plot_exp2_temp_time.png | a figure corresponding to the temperature values as function of time for each test of experiment 2 |
| plot_exp3_mass_temperature_dep.png | a figure corresponding to the mass-respiration and temperature-respiration relationships in experiment 3 |
| plot_exp3_oxy_time.png | a figure corresponding to the raw air saturation values as function of time for each test of experiment 3 |
| plot_exp3_oxy_time_post_acclim.png | a figure corresponding to the raw air saturation values as function of time and removing the acclimation period for each test of experiment 3 |
| plot_exp3_temp_time.png | a figure corresponding to the temperature values as function of time for each test of experiment 3 |
| plot_exp4_oxy_time.png | a figure corresponding to the raw air saturation values as function of time for each test of experiment 4 |
| plot_exp4_oxy_time_post_acclim.png | a figure corresponding to the raw air saturation values as function of time and removing the acclimation period for each test of experiment 4 |
| plot_exp4_temp_time.png | a figure corresponding to the temperature values as function of time for each test of experiment 4 |
| plot_exp5_mass_respiration_main.png | a figure corresponding to the mass-respiration relationship on log-log scale in experiment 5 for the main acclimation values |
| plot_exp5_mass_respiration_acclimation_90_105.png | a figure corresponding to the mass-respiration relationship on log-log scale in experiment 5 for an acclimation windows keeping only minutes 90-105 |
| plot_exp5_mass_respiration_acclimation_105_120.png | a figure corresponding to the mass-respiration relationship on log-log scale in experiment 5 for an acclimation windows keeping only minutes 105-120 |
| plot_exp5_oxy_time.png | a figure corresponding to the raw air saturation values as function of time for each test of experiment 5 |
| plot_exp5_oxy_time_withissues.png | a figure corresponding to the raw air saturation values as function of time for each test of experiment 5 coloring samples with issues in green |
| plot_exp5_oxy_time_post_acclim_main.png | a figure corresponding to the raw air saturation values as function of time and removing the acclimation period for each test of experiment 5 for the main acclimation values |
| plot_exp5_oxy_time_post_acclim_acclimation_90_105.png | a figure corresponding to the raw air saturation values as function of time and removing the acclimation period for each test of experiment 5 for an acclimation windows keeping only minutes 90-105 |
| plot_exp5_oxy_time_post_acclim_acclimation_105_120.png | a figure corresponding to the raw air saturation values as function of time and removing the acclimation period for each test of experiment 5 for an acclimation windows keeping only minutes 105-120 |
| plot_exp5_temp_time.png | a figure corresponding to the temperature values as function of time for each test of experiment 5 |
| relationship_biomass_biovolume.csv | Coefficients from the biomass-biovolume relationship derived from the biomass-biovolume data to calculate biovolume from biomass in experiments 1 to 5 |
| SessionInfo_2025-06-19.txt | the session information about the R version and R packages used when running the R code |

**Objects in the /output folder**

Once the scripts are run, the output folder should be populated by these
objects:

| Name | Description |
|:---|:---|
| Fig2_exp1_slope_oxygen_time_window.png | the figure 2 |
| Fig3_mass_temperature_dep_exp3_exp4.png | the figure 3 |
| Fig4_exp5_thermal_dependency.png | the figure 4 |
| FigS1_exp3_time_series_of_samples.png | the figure S1 |
| FigS2_exp1_time_series_of_samples.png | the figure S2 |
| FigS3_exp2_repeatability.png | the figure S3 |
| Tables_exp1.docx | word document containing the formatted tables of results from experiment 1 |
| Tables_exp2.docx | word document containing the formatted tables of results from experiment 2 |
| Tables_exp3.docx | word document containing the formatted tables of results from experiment 3 |
| Tables_exp4.docx | word document containing the formatted tables of results from experiment 4 |
| Tables_exp5.docx | word document containing the formatted tables of results from experiment 5 |
| Tables_exp5_varying_acclimation_time.docx | word document containing the formatted tables of results from experiment 5 with varying the acclimation time |
| Tables_biomass_biovolume.docx | word document containing the formatted tables from the biomass-biovolume relationship |

## 3.7. Description of other files

| Name | Description |
|:---|:---|
| 00_Analysis.Rproj | The R project file |
| README_exp1_to_5.docx | the present readme as a word file |
| README_exp1_to_5.html | the present readme as an html file |
| README_exp1_to_5.md | the present readme as a markdown file |
| README_exp1_to_5.rmd | the present readme as a Rmarkdown file |
| renv.lock | file with information about the R packages used to do the analysis. Users that want to re-create the R environment need to install R version 4.4.1 and the renv package version 1.0.9, and to call for the renv::restore() function in the R project to install the exact version of the packages used in the analysis |

# 4. Methodological information

## 4.1. Description of methods used for collection of data

A detailed explanation of the methods is provided in the related article
and its supplementary information, please refer to it for a full
understanding of the methods and results.

Briefly: Our aim was to demonstrate the use of the Presens SensorDish
Reader to use for measuring respiratory metabolism of invertebrates. We
performed a series of experiments testing :

- the long term stability and repeatability of measurements over a
  five-hour period and at two temperatures with crickets (experiment 1)
- the repeatability of measurements over six separate measurements over
  three days in firebugs (experiment 2)
- the mass- and temperature-dependency of respiration across species
  with seven species of terrestrial arthropods (experiment 3)
- the mass-dependency of respiration in aquatic settings with amphipods
  (experiment 4)
- a full thermal performance curve of respiration with snout beetles
  (experiment 5)

We performed the O2 concentration readings inside two Panasonic
MLR-352-PE incubators, with one SensorDish reader and one extension, as
well as 2 and 4 ml SensorVials depending on the experiment. For
measurements at different temperatures, we set up the SensorDish Reader
in one incubator and the SensorDish extension in the other. For
terrestrial arthropods, individuals were introduced individually in
SensorVials before the experiment by gently pushing them with a paint
brush. Control vials without invertebrates were set for each SensorDish.
For aquatic arthropods, individuals were placed in SensorVials filled
with river water. Control vials without invertebrates filled with river
water were set for each SensorDish. The vials were then placed in the
incubators set at the desired temperature in dark conditions, we
inputted the SensorVial calibration data, and we started measuring the
pO2 \[% Air Saturation\] values every minute for two hours. After that,
we stopped the measurement, removed the vials, and checked for dead or
unwell individuals. Depending on the experiment, the same individuals
were measured up to twice a day at different temperatures and weighed
after experiments. Data analyses were done in R. After extracting the
data, and removing one hour as an acclimation period and for samples to
reach the desired temperature (Fig. S1), the slopes S of the oxygen
concentration over time (O2 Proportion AirSat hour-1) were calculated
using a linear model for each replicate. We then calculated the average
slope of the control replicates ¯(S_cont ) for each trial and SensorDish
reader. Finally, based on the ideal gas law, we calculated respiratory
metabolic rates I in µmol O2 hour-1 using

I=(P_0 V(-1\*(S-¯(S_cont ))))/RT

Where P_0 is the partial pressure of ambient O2 in Pa thus 20.95 % of
the atmospheric pressure of 1.01325\*105 Pa at sea level, and here for
demonstration, also corrected for altitude (thus here, 96 % of
atmospheric pressure, as the Station is located at 350 m of altitude), V
is the volume of the sample tube in m3 minus the biovolume of the
assessed individual (see Appendix 1 in the manuscript), R the gas
constant (8.314 J K-1 mol-1) and T the temperature in Kelvin (Scafaro et
al., 2017). Note that the equation is approximate, as it does not take
into account the dilution of oxygen partial pressure by the addition of
CO2 partial pressure from the animal’s metabolism, nor by water vapour
produced by the animal. Note also that here that the correction of P_0
for altitude is mainly for demonstration here as the effect of altitude
would be negligible compared to daily variation of air pressure due to
weather variables, but could be more important for researchers doing
experiments at higher altitudes. We then studied (1) the repeatability
of the measurements throughout time with rptR package, (2) the
mass-dependency of respiration through linear models of log respiration
by log mass, (3) the temperature-dependency of respiration through
Boltzmann-Arrhenius models and Q_10 temperature coefficients, and (4)
full thermal performance curves of respiration though Sharpe-Schoolfield
models.

## 4.2. Instrument- or software-specific information needed to interpret the data

The data was originally collected with SDR SensorDish® Readers (PreSens
Precision Sensing, Regensburg, Germany), a small 24-channel reader for
non-invasive detection of oxygen through optical fluorescence-based
respirometry. Data was collected and read with a Windows 10 computer
equipped with the SDR Software v4.0.0. To reproduce the analyses, the
data should be read in R with the provided R scripts. The R version and
the version of the packages used to reproduce the data are found in the
renv.lock file, as well as for a more human readable file, in the
interm/SessionInfo_2026-07-10.txt file.

## 4.3. People involved with sample collection, processing, analysis and/or submission

Elvire Bestion designed the study. Evire Bestion and Nicolas Mouret
performed the first and second experiment, Elvire Bestion and Pau
Molina-Vila performed the third experiment, Maxime Stanislavek performed
the fourth experiment, Elvire Bestion and Laura Kouyoumdjian performed
the fifth experiment, Chloe Chabaud performed the biomass-biovolume
experiment. Elvire Bestion and Nicolas Mouret analysed the data, Elvire
Bestion and Nicolas Mouret wrote the first draft, and all authors
commented on the manuscript.

# 5. Data-specific information

## 5.1. Codebook for the raw datasets

**Format:** .txt files, with a header with 45 lines with information
about:

1.  Measurement Name
2.  Start Date/Time
3.  End Date/Time
4.  User Comment
5.  Meas. Created By
6.  SDR Serial No. 
7.  Serial number  
8.  MUX channel  
9.  PARAMETERS: Sig LED current, Ref LED current, Frequency, Sending
    interval, Pulse lenght, Red REF comp., Temperature comp.
10. FIRMWARE: version
11. measured Parameter
12. Calibration details for Oxygen :Batch No., O2_cal0, O2_cal2nd,
    O2_T0, O2_T2nd, O2_patm, O2_2nd

The dataset starts at line 47

**Number of variables:** 8

**Variable list:**

| Name | Description |
|:---|:---|
| Date/Time | the date-time stamp of each measurement |
| Time/Min. | the time in minute of each measurement |
| A1 | the measured oxygen levels (here in % air saturation) for the sample A1 |
| A2 | the measured oxygen levels (here in % air saturation) for the sample A2 |
| A3 | the measured oxygen levels (here in % air saturation) for the sample A3 |
| A4 | the measured oxygen levels (here in % air saturation) for the sample A4 |
| A5 | the measured oxygen levels (here in % air saturation) for the sample A5 |
| A6 | the measured oxygen levels (here in % air saturation) for the sample A6 |
| B1 | the measured oxygen levels (here in % air saturation) for the sample B1 |
| B2 | the measured oxygen levels (here in % air saturation) for the sample B2 |
| B3 | the measured oxygen levels (here in % air saturation) for the sample B3 |
| B4 | the measured oxygen levels (here in % air saturation) for the sample B4 |
| B5 | the measured oxygen levels (here in % air saturation) for the sample B5 |
| B6 | the measured oxygen levels (here in % air saturation) for the sample B6 |
| C1 | the measured oxygen levels (here in % air saturation) for the sample C1 |
| C2 | the measured oxygen levels (here in % air saturation) for the sample C2 |
| C3 | the measured oxygen levels (here in % air saturation) for the sample C3 |
| C4 | the measured oxygen levels (here in % air saturation) for the sample C4 |
| C5 | the measured oxygen levels (here in % air saturation) for the sample C5 |
| C6 | the measured oxygen levels (here in % air saturation) for the sample C6 |
| D1 | the measured oxygen levels (here in % air saturation) for the sample D1 |
| D2 | the measured oxygen levels (here in % air saturation) for the sample D2 |
| D3 | the measured oxygen levels (here in % air saturation) for the sample D3 |
| D4 | the measured oxygen levels (here in % air saturation) for the sample D4 |
| D5 | the measured oxygen levels (here in % air saturation) for the sample D5 |
| D6 | the measured oxygen levels (here in % air saturation) for the sample D6 |
| Tm \[°C\] | the set temperature of measurement (°C) |
| p \[mbar\] | the pressure (mbar) |
| Salinity \[g/1000g\] | the salinity \[g/1000g\] (irrelevant here) |
| T_internal \[°C\] | the internal temperature of the SDR |
| Error | whether the measurement is an error |

## 5.2. Codebook for the data_biomass_biovolume dataset

**Number of variables:** 5

**Number of rows:** 86

**Variable list:**

| Name | Description |
|:---|:---|
| Species | the species (identification) |
| Mass_invertebrate_mg | the mass of the individual (mg) |
| Mass_empty_tube_mg | the mass of the empty ependorf tube (mg) |
| Mass_tube_full_water_mg | the mass of the ependorf tube completely full of water (mg) |
| Mass_tube_full_water_invertebrate_mg | the mass of the ependorf tube containing an invertebrate individual as well as water (mg) |

## 5.3. Codebook for the template_exp1 dataset

**Number of variables:** 8

**Number of rows:** 49

**Variable list:**

| Name | Description |
|:---|:---|
| Batch_number | the batch number (identification) |
| SDR_number | the SDR number (identification) |
| Sample | the sample number, from A1 to D6 inside of the SDR (identification) |
| Temperature | the temperature at which the data was collected (°C) |
| Type_sample | whether the sample is a control or a cricket sample |
| Identity | the individual identity (identification) |
| Mass_mg | the individual mass (mg) |
| Dead_after_test | whether the individual died (1) or not (0) during the test |

**Missing data codes:** NA

## 5.4. Codebook for the template_exp2 dataset

**Number of variables:** 10

**Number of rows:** 289

**Variable list:**

| Name | Description |
|:---|:---|
| Batch_number | the batch number (identification) |
| SDR_number | the SDR number (identification) |
| Sample | the sample number, from A1 to D6 inside of the SDR (identification) |
| Test_number | the test number (identification) |
| Temperature | the temperature at which the data was collected (°C) |
| Type_sample | whether the sample is a control or a firebug sample |
| Identity | the individual identity (identification) |
| Mass_mg | the individual mass (mg) |
| Dead_before_test | whether the individual was dead (1) or not (0) before the test |
| Dead_after_test | whether the individual died (1) or not (0) during the test |

**Missing data codes:** NA

## 5.5. Codebook for the template_exp3 dataset

**Number of variables:** 11

**Number of rows:** 97

**Variable list:**

| Name | Description |
|:---|:---|
| Batch_number | the batch number (identification) |
| SDR_number | the SDR number (identification) |
| Sample | the sample number, from A1 to D6 inside of the SDR (identification) |
| Test_number | the test number (identification) |
| Temperature | the temperature at which the data was collected (°C) |
| Type_sample | the species name (or control for controls) |
| Identity | the individual identity (identification) |
| Mass_mg | the individual mass (mg) |
| Nb_individuals | the number of individuals in each sample |
| Dead_before_test | whether the individual was dead (1) or not (0) before the test |
| Dead_after_test | whether the individual died (1) or not (0) during the test |

**Missing data codes:** NA

## 5.6. Codebook for the template_exp4 dataset

**Number of variables:** 9

**Number of rows:** 48

**Variable list:**

| Name | Description |
|:---|:---|
| SDR_number | the SDR number (identification) |
| Batch_number | the batch number (identification) |
| Sample | the sample number, from A1 to D6 inside of the SDR (identification) |
| Test_number | the test number (identification) |
| Temperature | the temperature at which the data was collected (°C) |
| Type_sample | whether the sample is a control or a amphipod sample |
| Identity | the individual identity (identification) |
| Population | the identity of the population (identification) |
| Dry_mass_mg | the individual dry mass after oven-drying at 60°C (mg) |

**Missing data codes:** NA

## 5.7. Codebook for the template_exp5 dataset

**Number of variables:** 7

**Number of rows:** 529

**Variable list:**

| Name | Description |
|:---|:---|
| SDR_number | the SDR number (identification) |
| Sample | the sample number, from A1 to D6 inside of the SDR (identification) |
| Type_sample | whether the sample is a control or a snout beetle sample |
| Identity | the individual identity (identification) |
| Mass_mg | the individual mass (mg) |
| Test_number | the test number (identification) |
| Test_info | whether the individual alive (Alive), unwell (UnwellAfter), or dead (DeadAfter) after the test, or whether the sample was a control (Control) or without a vial (NoSensor) |

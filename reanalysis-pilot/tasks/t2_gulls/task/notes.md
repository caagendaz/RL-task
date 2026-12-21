# Notes from the authors' analysis records (herring gull yolk testosterone)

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

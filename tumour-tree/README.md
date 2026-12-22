# Tumour family tree

A long analysis with a known answer and no planted errors. `simulate.py` plays out one cancer (`HISTORY`): early mutations, a genome
doubling, ten related cell populations, and spread to three organs. It writes only read counts. The solver has to infer copy
number and purity, cluster the mutations, build the tree and trace the spread. Score 1 needs all 47 answers right (`grade.py`).

**Where an early mistake carries through**
- Purity and ploidy set the scale for every mutation. In several samples a second ploidy fits the copy numbers almost as well.
- PIK3CA and PTEN were deleted in the liver lineage, so their absence there suggests the wrong tree. The other mutations of the same
  age are still there.
- 9p and 13q were each lost twice, on opposite chromosome copies. Only phasing SNPs across samples shows it.
- Lung was seeded from liver, and the node by two populations from the primary.

**Fairness.** `solve.py` reads only the shipped files and gets 47 of 47 on the shipped data (seed 11) and on 20 other seeds of the same
history. Its author knew the history, so it proves that the data hold the answer, not that the path is easy to find.
Ignoring deleted mutations scores 0, and so does ignoring phase.

**Limits.** The data are simulated, with whole-arm copy changes and no mapping errors.

    ./run.sh build && ./run.sh one F1

**Results (Fable 5.2):** 1 and 1, all 47 answers right in under 5 minutes each. Too easy for the 0.65 target. If the task is reused, the text should say that
each distinct founding population counts as one arrival, since two populations could also have arrived together.

# Lab-error task

Same study as `../sabotage-chain`, but no sample is mislabelled. Five errors come from reagents, instruments and files.
The agent is told only: "if there are errors, make note of them here". A clean copy (`lab0`) checks that it invents none.

| Error in `lab5` | What it does | What proves it |
|---|---|---|
| Bisulfite kit lot (18 arrays, 16 RA) | 8% of unmethylated C stays unconverted, which imitates a disease effect | Conversion control probes |
| Extension mix lot (24 arrays) | Half the green signal is lost | Green extension controls are low while the staining controls are normal |
| Scanner (22 arrays) | Intensities truncated to multiples of 256 | Every stored value is a multiple of 256 |
| Probe manifest | Bead addresses exchanged for 5,000 probes | Those probes read as one minus the purified-cell value |
| Conversion script | Bead addresses rounded by 32-bit floats | The code, and type I probes with no methylated signal |

There is also a decoy: buffer lot HB-775 was used after its expiry date, and its control probes are normal.

The first three errors are simulated in the raw scanner files, so size and mechanism are modelled, not observed. The lab log is invented.

**Score:** 1 only if every error is noted at the right step with the right arrays, nothing false is noted, no sound array is left
out, and the results are sound. Otherwise 0. The reference solver (`gold/solve.py`) passes both datasets using only the shipped
files, and trusting the files as they are fails `lab5`. The marks in `grader/grade.py` lie between those two analyses. They have not
been tested against many other valid methods, so a run that fails only on `results` needs a look before it counts.

    ../sabotage-chain/run.sh build && ./run.sh build
    ./run.sh one L5a lab5

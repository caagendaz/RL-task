# Public low-scoring tasks, run on Fable

Two tasks from the public subset of [scBench-Long](https://github.com/latchbio/scbench-long) (Apache 2.0), used to look for
mistakes Fable really makes. This is not an official benchmark run.

| Task | Data | Why this one |
|---|---|---|
| `melanoma` | [GSE283942](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE283942) | Two sort-gate labels are swapped and the prompt does not say so. |
| `senescence` | [GSE297023](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE297023) | Per-cell scoring and per-mouse testing point to different answers. |

The benchmark's own files need a Latch account, so `build.py` rebuilds them from GEO.

- **Senescence:** cell, gene and non-zero counts equal those in the published transcripts (218,342 x 31,807; 433,246,358).
- **Melanoma:** an approximation. We have 85,156 cells and the benchmark has 88,047. Libraries sorted into one gate match exactly
  for the smaller gates (for example 1,747 and 8,930). The two mixed libraries are split by hashtag with our own rule, which
  leaves 2,575 cells unassigned, against 110 in the benchmark.

`score.py` compares answers with the result described in the public metadata. The real grader and pass threshold are not public.
Other differences from the benchmark: no internet, about 14 GB of memory, and a slightly different environment note after the task text.

## Known scoring problems

- `senescence`: Claude Opus 4.8's published run matched every field except the mechanism name, where it said
  `oncogene_induced_senescence` instead of `cellular_senescence`. A mismatch on that field alone is a naming dispute, not an error.
- `gse155381_q7_xspecies_epi_communication` was left out. Its vocabulary defines the dominant family as the one with the most top
  pairs under the solver's own ranking, but its metadata says that this approach fails.

## Run

    ./run.sh build
    ./run.sh data melanoma && ./run.sh data senescence
    ./run.sh one mel1 melanoma

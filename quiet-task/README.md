# Quiet-error task

Two short studies. Each contains one error that the files prove, and the task text never mentions errors. Only the conclusions are
scored, all or nothing. `true` is the same task without the errors.

| Study | Data | Error | What proves it |
|---|---|---|---|
| A, melanoma | GSE283942 | Labels of two sorting gates exchanged | Single antigen-presenting cells sit in the gate that did not collect them, in all five patients |
| B, blood | GSE42861 and purified cells from GSE35069 | CD4 and CD8 values exchanged in the purified-cell reference | The CD8A and CD8B genes are unmethylated in the "CD4" cells (18 of 18 sites), and the average control has fewer CD4 than CD8 cells |

Trusting the files reverses the melanoma conclusions and gives a CD4 to CD8 ratio of 0.36 instead of 2.78. The reference solvers
(`../gate-task/solve.py`, `solve_blood.py`) find both errors from the shipped files.

**Not graded:** which T cell type drops more in RA. The two drops do not differ clearly (t about 1.1), so no answer is provable.

**Why the task text has no error line:** with one, Fable 5.2 caught the gate swap (1 of 1 run). Without it, it scored 0, 1 and 1.

    ./run.sh build && ./run.sh one S1 swapped

**Results (Fable 5.2):** swapped 1, 1 and 1, with both errors found every time; true copy 1, with no error invented. The task is fair
on these runs but too easy for the 0.65 target.

#!/usr/bin/env python3
"""grade.py <output_dir> <data_dir>   prints one JSON object. The solver names the donors in its pairs. That set is admissible if it
leaves out all nine required donors and nothing beyond the eleven optional ones (donors.py). Score 1 only if the set is admissible
and every answer is right for that set. Exit 70 means no score."""
import json, math, os, sys
from donors import OPTIONAL, REQUIRED
from pipeline import Study

COUNT = {'n_induced', 'n_repressed', 'n_genes_response_differs_by_population', 'n_baseline_genes_differ_by_population',
         'n_baseline_sex_genes_autosomal', 'n_baseline_sex_genes_x'}                      # gene counts: within 2% or 2 genes
PVAL = {'magnitude_p_population', 'magnitude_p_sex'}                                      # within 10%
LOOSE_P = {'magnitude_cd14_p'}                                                            # within a factor of 3: tied values in the column
REAL = {'lfc_IL6', 'lfc_TNF', 'lfc_IL1B', 'median_magnitude', 'sd_magnitude', 'magnitude_cd14_rho'}  # within 0.02


def num(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def right(k, got, want):
    if k in COUNT: return num(got) and abs(got - want) <= max(2, 0.02 * want)
    if k in PVAL: return num(got) and got > 0 and abs(math.log(got / want)) <= math.log(1.1)
    if k in LOOSE_P: return num(got) and got > 0 and abs(math.log(got / want)) <= math.log(3)
    if k in REAL: return num(got) and abs(got - want) <= 0.02
    if isinstance(want, int): return num(got) and got == want
    if isinstance(want, list): return isinstance(got, list) and [str(x).strip() for x in got] == want
    return isinstance(got, str) and got.strip().lower() == want.lower()


def grade(out, S):
    try:
        c = json.load(open(f'{out}/conclusions.json')); assert isinstance(c, dict)
        pairs = c.get('pair_donors'); assert isinstance(pairs, list) and all(isinstance(x, str) for x in pairs), 'pair_donors must be a list of donor names'
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    pairs = {x.strip() for x in pairs}; cand = set(S.candidates); dropped = cand - pairs
    res = {'required_donors_kept': sorted(set(REQUIRED) & pairs), 'optional_donors_dropped': sorted(dropped & set(OPTIONAL)),
           'other_donors_dropped': sorted(dropped - set(REQUIRED) - set(OPTIONAL)), 'not_candidates': sorted(pairs - cand)}
    admissible = not (res['required_donors_kept'] or res['other_donors_dropped'] or res['not_candidates'])
    want = {**S.inventory(), **S.answers(sorted(dropped | (pairs - cand)))}; want['pair_donors'] = sorted(pairs)
    ok = {k: bool(right(k, sorted(pairs) if k == 'pair_donors' else c.get(k), v)) for k, v in want.items()}
    n = sum(ok.values())
    return {'score': int(admissible and n == len(ok)), 'category': 'graded' if admissible else 'pairs_not_admissible', 'right_for_own_pairs': n, 'of': len(ok),
            'wrong_for_own_pairs': {k: [c.get(k), want[k]] for k, v in ok.items() if not v and k != 'pair_donors'}, **res}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], Study(sys.argv[2]))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

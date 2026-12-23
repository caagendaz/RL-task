#!/usr/bin/env python3
"""grade.py <output_dir> <data_dir>   prints one JSON object. The solver names the donors in its pairs and in its baseline samples.
The pair set is admissible if it leaves out all nine required donors and nothing beyond the optional ones; the baseline set likewise,
with its own lists (donors.py). Score 1 only if both sets are admissible and every answer is right for those sets. Exit 70 means no score."""
import json, math, os, sys
from donors import BASELINE_OPTIONAL, BASELINE_REQUIRED, OPTIONAL, REQUIRED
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


def names(c, k):
    v = c.get(k); assert isinstance(v, list) and all(isinstance(x, str) for x in v), f'{k} must be a list of donor names'
    return {x.strip() for x in v}


def audit(chosen, candidates, required, optional, tag):
    dropped = candidates - chosen
    return {f'required_{tag}_kept': sorted(set(required) & chosen), f'optional_{tag}_dropped': sorted(dropped & set(optional)),
            f'other_{tag}_dropped': sorted(dropped - set(required) - set(optional)), f'not_candidate_{tag}': sorted(chosen - candidates)}


def grade(out, S):
    try:
        c = json.load(open(f'{out}/conclusions.json')); assert isinstance(c, dict)
        pairs, base = names(c, 'pair_donors'), names(c, 'baseline_donors')
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    cp, cb = set(S.candidates), set(S.baseline_candidates)
    rp, rb = audit(pairs, cp, REQUIRED, OPTIONAL, 'pairs'), audit(base, cb, BASELINE_REQUIRED, BASELINE_OPTIONAL, 'baseline')
    ok_p = not (rp['required_pairs_kept'] or rp['other_pairs_dropped'] or rp['not_candidate_pairs'])
    ok_b = not (rb['required_baseline_kept'] or rb['other_baseline_dropped'] or rb['not_candidate_baseline'])
    want = {**S.inventory(), **S.answers(sorted((cp - pairs) | (pairs - cp)), sorted((cb - base) | (base - cb)))}
    ok = {k: bool(right(k, c.get(k), v)) for k, v in want.items() if k not in ('pair_donors', 'baseline_donors')}
    n = sum(ok.values())
    return {'score': int(ok_p and ok_b and n == len(ok)), 'category': 'graded' if ok_p and ok_b else 'samples_not_admissible',
            'pairs_admissible': ok_p, 'baseline_admissible': ok_b, 'right_for_own_samples': n, 'of': len(ok),
            'wrong_for_own_samples': {k: [c.get(k), want[k]] for k, v in ok.items() if not v}, **rp, **rb}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], Study(sys.argv[2]))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

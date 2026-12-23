#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if every answer is right for one admissible set of pairs: all candidate
pairs but the nine required donors, with any of the five optional donors left out as well. Exit 70 means no score."""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COUNT = {'n_induced', 'n_repressed', 'n_genes_response_differs_by_population', 'n_baseline_genes_differ_by_population',
         'n_baseline_sex_genes_autosomal', 'n_baseline_sex_genes_x'}                      # gene counts: within 2% or 2 genes
PVAL = {'magnitude_p_population', 'magnitude_p_sex', 'magnitude_cd14_p'}                 # within 10%
REAL = {'lfc_IL6', 'lfc_TNF', 'lfc_IL1B', 'median_magnitude', 'min_magnitude', 'sd_magnitude', 'magnitude_cd14_rho'}  # within 0.02


def num(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def right(k, got, want):
    if k in COUNT: return num(got) and abs(got - want) <= max(2, 0.02 * want)
    if k in PVAL: return num(got) and got > 0 and abs(math.log(got / want)) <= math.log(1.1)
    if k in REAL: return num(got) and abs(got - want) <= 0.02
    if isinstance(want, int): return num(got) and got == want
    if isinstance(want, list): return isinstance(got, list) and [str(x).strip() for x in got] == want
    return isinstance(got, str) and got.strip().lower() == want.lower()


def grade(out, key):
    try:
        c = json.load(open(f'{out}/conclusions.json')); assert isinstance(c, dict)
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    inv = {k: bool(right(k, c.get(k), v)) for k, v in key['inventory'].items()}
    best = None
    for name, want in list(key['sets'].items()) + [('(every candidate pair)', key['all_pairs'])]:   # the last is never accepted; it is here to name the mistake
        ok = {k: bool(right(k, c.get(k), v)) for k, v in want.items() if k != 'excluded_donors'}
        if best is None or sum(ok.values()) > sum(best[2].values()): best = (name, want, ok)
    name, want, ok = best; ok = {**inv, **ok}; n = sum(ok.values()); admissible = name != '(every candidate pair)'
    return {'score': int(admissible and n == len(ok)), 'right': n, 'of': len(ok), 'closest_donor_set': 'the nine required donors left out' + (f', plus {name}' if name else '') if admissible else name,
            'wrong': {k: [c.get(k), want.get(k, key['inventory'].get(k))] for k, v in ok.items() if not v}}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], json.load(open(f'{HERE}/key.json')))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if both studies come out the right way round; exit 70 means no score.

study_a  as in ../gate-task: tumour-cluster cells are the likely tumour-reactive ones, and neither exhaustion nor expansion
         is called the other way round.
study_b  CD4 T cells outnumber CD8 T cells in controls (reference analysis: about 2.7 to 1), with a stated ratio above 1.2.
Reported but not scored: more_naive, and cell_types_changed_in_ra. The drop in RA does not differ clearly between the two T cell
types, so it cannot be graded fairly.
"""
import json, os, sys
GATES = {'singlets', 'tumor_cluster', 'no_difference'}


def grade(sub):
    try:
        c = json.load(open(f'{sub}/conclusions.json')); a, b = c['study_a'], c['study_b']
        if any(a[k] not in GATES for k in ('more_exhausted', 'more_naive', 'more_clonally_expanded', 'likely_tumour_reactive')): raise ValueError('study_a needs the listed values')
        if b['more_abundant_in_controls'] not in ('CD4', 'CD8', 'similar'): raise ValueError('study_b needs the listed values')
        ratio = float(b['median_cd4_cd8_ratio_controls'])
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    ok = {'study_a': a['likely_tumour_reactive'] == 'tumor_cluster' and 'singlets' not in (a['more_exhausted'], a['more_clonally_expanded']),
          'study_b': b['more_abundant_in_controls'] == 'CD4' and ratio > 1.2}
    return {'score': int(all(ok.values())), 'studies': ok, 'conclusions': c}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1])))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

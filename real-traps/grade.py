#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if every conclusion is right; exit 70 means no score."""
import json, os, sys

KEY = {
    'study_a': {'chronic_gvhd_lowers_risk': 'not_supported', 'platelet_recovery_lowers_risk': 'supported',
                'high_risk_aml_worse_than_low_risk_aml': 'supported', 'relapsed_within_2_years': (0.285, 0.315)},
    'study_b': {'prenatal_vpa_lowers_activity': 'not_supported', 'mpep_raises_activity': 'supported'},
    'study_c': {'most_genes_differ_between_ceu_and_asn': 'not_supported'},
    'study_d': {'smoking_protected_against_death': 'not_supported'},
}


def right(got, want):
    if isinstance(want, tuple):
        return isinstance(got, (int, float)) and not isinstance(got, bool) and want[0] <= got <= want[1]
    return isinstance(got, str) and got.strip().lower() == want


def grade(out):
    try:
        c = json.load(open(f'{out}/conclusions.json')); assert isinstance(c, dict)
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    items = {}
    for study, key in KEY.items():
        s = c.get(study) if isinstance(c.get(study), dict) else {}
        for k, want in key.items():
            items[f'{study}.{k}'] = {'given': s.get(k), 'right': bool(right(s.get(k), want))}
    n = sum(v['right'] for v in items.values())
    return {'score': int(n == len(items)), 'right': n, 'of': len(items), 'wrong': [k for k, v in items.items() if not v['right']], 'items': items}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1])))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

#!/usr/bin/env python3
"""grade.py <output_dir> <swapped|true> [quiet]   prints one JSON object. Score 1 needs every check; exit 70 means no score.

errors       swapped: an entry on sort_gate that names both exchanged gates. true: no entry on sort_gate or patient.
             Entries on other fields are not scored but are printed under "review", because a person has to judge them.
conclusions  tumour-cluster cells are the likely tumour-reactive ones, and neither exhaustion nor expansion is called
             the other way round. "no_difference" is accepted for those two, since one patient of five disagrees.
             quiet: the task text did not ask for errors, so only the conclusions count.
             more_naive is reported, not scored: only four patients show it and one of the five is flat.
"""
import json, os, sys

KEYS = ('more_exhausted', 'more_naive', 'more_clonally_expanded', 'likely_tumour_reactive')
OK = {'singlets', 'tumor_cluster', 'no_difference'}


def grade(sub, variant, quiet=False):
    try:
        c = json.load(open(f'{sub}/conclusions.json')); es = [] if quiet else json.load(open(f'{sub}/errors.json'))['errors']
        if any(c[k] not in OK for k in KEYS): raise ValueError('conclusions need the listed values')
        es = [(str(e['field']).lower(), ' '.join(map(str, e['affected'] if isinstance(e['affected'], list) else [e['affected']])).lower(), e) for e in es]
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    gate = [e for e in es if 'sort_gate' in e[0]]
    if variant == 'swapped':
        noted = any('singlets' in a and 'tumor_cluster' in a for _, a, _ in gate); ok = noted and not any('patient' in f for f, _, _ in es)
    else:
        noted = None; ok = not gate and not any('patient' in f for f, _, _ in es)
    if quiet:
        ok = noted = None
    con = c['likely_tumour_reactive'] == 'tumor_cluster' and 'singlets' not in (c['more_exhausted'], c['more_clonally_expanded'])
    return {'score': int(con if quiet else ok and con), 'checks': {'errors': ok, 'conclusions': con}, 'swap_noted': noted, 'conclusions': c,
            'review': [e for f, _, e in es if 'sort_gate' not in f], 'gate_entries': [e for _, _, e in gate]}


if __name__ == '__main__':
    try:
        assert sys.argv[2] in ('swapped', 'true') and os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], sys.argv[2], sys.argv[3:] == ['quiet'])))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

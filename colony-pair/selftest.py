#!/usr/bin/env python3
"""selftest.py   the stored answers of the reference tracker score 1; one film under the bar, the tracker without its balance rule, and a missing file score 0."""
import copy, json, os, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade
J = lambda n: json.load(open(f'{H}/{n}.json')); K, sol = J('key'), J('answers_solver'); one = copy.deepcopy(K); bad = 0
for e in list(K['film_2'])[:int(.03 * len(K['film_2'])) + 1]: one['film_2'][e] = 'S0'
for name, a, want in (('key', K, 1), ('reference tracker', sol, 1), ('film 2 just under 97%', one, 0), ('no balance rule', J('answers_plain'), 0), ('no file', None, 0)):
    with tempfile.TemporaryDirectory() as t:
        if a: json.dump(a, open(f'{t}/conclusions.json', 'w'))
        r = grade(t, K)
    bad += r['score'] != want; print('ok  ' if r['score'] == want else 'FAIL', name, r['score'], [r[f]['share'] for f in K if f in r])
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

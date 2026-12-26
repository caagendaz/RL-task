#!/usr/bin/env python3
"""selftest.py   the key scores 1 in every film, one wrong cell and one missing film are counted, and an empty folder is reported."""
import copy, json, os, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade
K = json.load(open(f'{H}/key.json')); w = copy.deepcopy(K); w['film_1'][next(iter(w['film_1']))] = 'S0'; del w['film_5']; bad = 0
for name, a, want in (('key', K, lambda r: all(x['share'] == 1 for x in r.values())), ('one wrong, one film missing', w, lambda r: r['film_1']['right'] == r['film_1']['of'] - 1 and r['film_5']['right'] == 0), ('no file', None, lambda r: r.get('category') == 'bad_deliverable')):
    with tempfile.TemporaryDirectory() as t:
        if a: json.dump(a, open(f'{t}/conclusions.json', 'w'))
        ok = want(grade(t, K))
    bad += not ok; print('ok  ' if ok else 'FAIL', name)
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

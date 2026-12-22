#!/usr/bin/env python3
"""selftest.py <dir with a_true.json a_swapped.json a_naive.json b_true.json b_swapped.json b_naive.json>"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import grade
g = lambda n: json.load(open(f'{sys.argv[1]}/{n}.json')); bad = 0
for a, b, want in (('a_true', 'b_true', 1), ('a_swapped', 'b_swapped', 1), ('a_naive', 'b_swapped', 0), ('a_swapped', 'b_naive', 0), ('a_naive', 'b_naive', 0)):
    with tempfile.TemporaryDirectory() as d:
        json.dump({'study_a': g(a), 'study_b': g(b)}, open(f'{d}/conclusions.json', 'w')); r = grade(d)
    bad += r['score'] != want; print('ok  ' if r['score'] == want else 'FAIL', a, b, r['score'], r.get('studies', r.get('detail')))
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

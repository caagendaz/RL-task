#!/usr/bin/env python3
"""selftest.py <data_dir>   key scores 1; the stored plain-overlap answers, the nearest start cell and a missing file score 0."""
import json, os, sys, tempfile
import pandas as pd
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade
D = sys.argv[1]; J = lambda n: json.load(open(f'{H}/{n}.json')); K, sol = J('key'), J('answers_solver'); s, e = (pd.read_csv(f'{D}/{n}_cells.csv') for n in ('start', 'end'))
near = dict(zip(e.cell, s.cell.values[cKDTree(s[['x', 'y']]).query(e[['x', 'y']])[1]])); bad = 0
two = dict(sol); [two.__setitem__(k, 'S0') for k in list(K)[:int(.02 * len(K)) + 1]]
for name, a, want in (('reference solver', sol, 1), ('just over 2% wrong', two, 0), ('plain overlap', J('answers_plain'), 0), ('nearest start cell', near, 0), ('no file', None, 0)):
    with tempfile.TemporaryDirectory() as t:
        if a: json.dump(a, open(f'{t}/conclusions.json', 'w'))
        r = grade(t, K)
    bad += r['score'] != want; print('ok  ' if r['score'] == want else 'FAIL', name, r['score'], r.get('share'))
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

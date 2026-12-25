#!/usr/bin/env python3
"""selftest.py <data_dir>   the reference method, which reads only the shipped files, scores 1; one film just under the bar, nearest-cell tracing and unreadable files score 0. About 11 minutes on 4 cores."""
import copy, csv, json, os, subprocess, sys, tempfile
import numpy as np
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade, PASS
K = json.load(open(f'{H}/key.json')); D = sys.argv[1]; bad = 0
def reference():
    with tempfile.TemporaryDirectory() as t: subprocess.run([sys.executable, f'{H}/trace_growth.py', D, f'{t}/a.json'], check=True); return json.load(open(f'{t}/a.json'))
def scaled(f):
    """no tracing: shrink the last colony onto the first and take the nearest cell"""
    R = [list(csv.DictReader(open(f'{D}/{f}/{n}_cells.csv'))) for n in ('start', 'end')]; a, b = (np.array([[int(r['x']), int(r['y'])] for r in x], float) for x in R)
    return {r['cell']: R[0][i]['cell'] for r, i in zip(R[1], cKDTree(a).query((b - b.mean(0)) * (a.std(0) / b.std(0)) + a.mean(0))[1])}
def check(name, ok, *more): global bad; bad += not ok; print('ok  ' if ok else 'FAIL', name, *more, flush=True)
def graded(write):
    with tempfile.TemporaryDirectory() as t: write(f'{t}/conclusions.json'); return grade(t, K)
dump = lambda a: lambda p: json.dump(a, open(p, 'w'))
one = copy.deepcopy(K)
for e in list(K['film_2'])[:int((1 - PASS) * len(K['film_2'])) + 1]: one['film_2'][e] = 0
for name, a, want in (('key', K, 1), ('film 2 just under the bar', one, 0), ('nearest cell after scaling', {f: scaled(f) for f in K}, 0), ('reference method', reference(), 1)):
    r = graded(dump(a)); check(name, r['score'] == want, r['score'], [r[f]['share'] for f in K])
check('no file', graded(lambda p: None)['score'] == 0); check('link to the key', graded(lambda p: os.symlink(f'{H}/key.json', p))['score'] == 0); check('pipe', graded(os.mkfifo)['score'] == 0)
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

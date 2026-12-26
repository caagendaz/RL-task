#!/usr/bin/env python3
"""selftest.py <data_dir>   the key scores 1, also 1 frame off; 2 frames off, a nearest-cell guess and a missing file score 0."""
import copy, csv, json, os, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade
K = json.load(open(f'{H}/key.json')); D = sys.argv[1]
def shift(d):
    k = copy.deepcopy(K); [v.update(born_frame=v['born_frame'] + d) for f in k.values() for v in f.values() if v['born_frame']]; return k
near = copy.deepcopy(K)
for f in K:
    r = {t: [(x['cell'], int(x['x']), int(x['y'])) for x in csv.DictReader(open(f'{D}/{f}/{t}_cells.csv'))] for t in ('start', 'end')}
    for e, x, y in r['end']: near[f][e]['ancestor'] = min(r['start'], key=lambda s: (s[1] - x) ** 2 + (s[2] - y) ** 2)[0]
bad = 0
for name, ans, want in (('key', K, 1), ('1 frame late', shift(1), 1), ('2 frames late', shift(2), 0), ('nearest start cell', near, 0), ('no file', None, 0)):
    with tempfile.TemporaryDirectory() as t:
        if ans: json.dump(ans, open(f'{t}/conclusions.json', 'w'))
        r = grade(t, K)
    bad += r['score'] != want; print('ok  ' if r['score'] == want else 'FAIL', name, r['score'], r.get('cells_right'), '/', r.get('of'))
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

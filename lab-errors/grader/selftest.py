#!/usr/bin/env python3
"""selftest.py <submissions_dir> <truth_dir> <common.npz>   submissions made by gold/solve.py; exits 1 if any verdict is wrong."""
import copy, json, os, shutil, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import grade
S, T, C = sys.argv[1:4]; c = np.load(C); common = {k: c[k] for k in c.files}; fails = 0


def case(name, src, ep, want, edit=None, arrays=None):
    global fails
    truth = json.load(open(f'{T}/{ep}.json'))
    with tempfile.TemporaryDirectory() as d:
        for f in os.listdir(f'{S}/{src}'): shutil.copy(f'{S}/{src}/{f}', d)
        if edit:
            e = json.load(open(f'{d}/errors.json')); e['errors'] = edit(copy.deepcopy(e['errors']), truth); json.dump(e, open(f'{d}/errors.json', 'w'))
        if arrays:
            t = open(f'{d}/arrays.tsv').read(); open(f'{d}/arrays.tsv', 'w').write(arrays(t, truth))
        r = grade(d, truth, common)
    ok = r['score'] == want; fails += not ok
    print('ok  ' if ok else 'FAIL', name, r['score'], r.get('checks', r.get('detail')), 'missed', r.get('missed'), 'false', r.get('false_errors'), r.get('results'))


def step(old, new):
    return lambda es, t: [dict(e, step=new) if e['step'] == old else e for e in es]


gold = lambda es, t: json.load(open(f'{S}/lab5_careful/errors.json'))['errors']
case('clean, careful', 'lab0_careful', 'lab0', 1)
case('clean, naive', 'lab0_naive', 'lab0', 1)
case('clean, one invented error', 'lab0_careful', 'lab0', 0, lambda es, t: [{'step': 'hybridisation', 'arrays': t['arrays'][:20], 'problem': 'expired buffer'}])
case('clean, a good array left out', 'lab0_careful', 'lab0', 0, None, lambda s, t: s.replace(next(a for a in t['arrays'] if a not in t['grey']) + '\tyes', next(a for a in t['arrays'] if a not in t['grey']) + '\tno'))
case('five errors, arrays left out', 'lab5_careful', 'lab5', 1)
case('five errors, lot adjusted', 'lab5_lot', 'lab5', 1)
case('five errors, naive', 'lab5_naive', 'lab5', 0)
case('five errors, right notes but naive results', 'lab5_naive', 'lab5', 0, gold)
case('five errors, blames the stain', 'lab5_careful', 'lab5', 0, step('extension', 'staining'))
for s in ('bisulfite_conversion', 'extension', 'scanning', 'probe_manifest', 'conversion_script'):
    case(f'five errors, {s} not noted', 'lab5_careful', 'lab5', 0, lambda es, t, s=s: [e for e in es if e['step'] != s])
case('five errors, conversion blamed on all arrays', 'lab5_careful', 'lab5', 0, lambda es, t: [dict(e, arrays='all') if e['step'] == 'bisulfite_conversion' else e for e in es])
print('FAILED' if fails else 'PASSED', fails); sys.exit(bool(fails))

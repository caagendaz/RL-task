#!/usr/bin/env python3
"""selftest.py <data_dir>   the reference analysis and a joint model with chip score 1; skipping the cell mix, reporting nothing anywhere, and a missing file score 0."""
import json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade
K = json.load(open(f'{H}/key.json')); bad = 0
with tempfile.TemporaryDirectory() as t:
    ps = [subprocess.Popen([sys.executable, f'{H}/solve.py', sys.argv[1], f'{t}/{n}', *a], stdout=subprocess.DEVNULL) for n, a in (('good', []), ('joint', ['--joint', '--chip']), ('no_cells', ['--no-cells']))]; assert not any(p.wait() for p in ps)
    shutil.copytree(f'{t}/good', f'{t}/nothing'); open(f'{t}/nothing/girls_v_boys.csv', 'w').write('site\n'); c = json.load(open(f'{t}/good/conclusions.json')); json.dump({k: 'not supported' for k in c}, open(f'{t}/nothing/conclusions.json', 'w'))
    shutil.copytree(f'{t}/good', f'{t}/missing'); os.remove(f'{t}/missing/babies.csv')
    for n, want in (('good', 1), ('joint', 1), ('no_cells', 0), ('nothing', 0), ('missing', 0)):
        r = grade(f'{t}/{n}', K); bad += r['score'] != want; print('ok  ' if r['score'] == want else 'FAIL', n, r['score'], [k for k, v in r.items() if isinstance(v, dict) and not v['pass']], [v.get('sites') for v in r.values() if isinstance(v, dict) and 'sites' in v])
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

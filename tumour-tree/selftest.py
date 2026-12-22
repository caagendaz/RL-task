#!/usr/bin/env python3
"""selftest.py <data_dir> [seeds...]   the full solver must score 1 on the shipped data (and on other seeds); each shortcut must score 0."""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade


def run(job):
    data, flag, seed = job
    with tempfile.TemporaryDirectory() as t:
        if seed: data = f'{t}/d'; subprocess.run([sys.executable, f'{H}/simulate.py', seed, data, f'{t}/truth.json'], check=True)
        os.mkdir(f'{t}/o'); p = subprocess.run([sys.executable, '-W', 'ignore', f'{H}/solve.py', data, f'{t}/o/conclusions.json', *flag], capture_output=True, text=True)
        return (grade(f'{t}/o') if p.returncode == 0 else {'score': 0, 'wrong': p.stderr[-300:]})


jobs = [(sys.argv[1], [], None)] + [(sys.argv[1], [f], None) for f in ('--no-loss', '--no-phase')] + [(None, [], s) for s in sys.argv[2:]]
bad = 0
with ThreadPoolExecutor(4) as ex:
    for (d, f, s), r in zip(jobs, ex.map(run, jobs)):
        want = 0 if f else 1; bad += r['score'] != want
        print('ok  ' if r['score'] == want else 'FAIL', f'seed {s}' if s else 'shipped data', *f, r['score'], f"{r.get('correct')}/{r.get('of')}", r.get('wrong') if not f or r['score'] else '')
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

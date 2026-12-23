#!/usr/bin/env python3
"""selftest.py <data_dir>   The reference solver must find the required donors in both sample sets and score 1, and the shortcuts must score 0.
Ends with PASSED 0 on success."""
import json, os, subprocess, sys, tempfile
from donors import BASELINE_OPTIONAL, BASELINE_REQUIRED, OPTIONAL, REQUIRED
from grade import grade
from pipeline import Study
here = os.path.dirname(os.path.abspath(__file__)); d = sys.argv[1]; bad = 0; S = Study(d); R = set(REQUIRED); BR = set(BASELINE_REQUIRED)


def check(name, ok):
    global bad; bad += not ok; print(('ok   ' if ok else 'FAIL ') + name)


def run(*mode):
    o = tempfile.mkdtemp(); p = subprocess.run([sys.executable, f'{here}/solve.py', d, o, *mode], check=True, capture_output=True, text=True)
    return o, grade(o, S), json.loads(p.stdout)


o, g, ex = run(); ref = json.load(open(f'{o}/conclusions.json'))
check('reference solver finds exactly the nine required pair donors', set(ex['excluded']) == R)
check('reference solver finds exactly the ten required baseline donors', set(ex['excluded_baseline']) == BR)
check(f'reference solver scores 1 on {g.get("of")} answers', g['score'] == 1 and g['of'] == 37)
_, g, _ = run('naive'); check('using every sample scores 0 though its numbers are right for its samples', g['score'] == 0 and g['right_for_own_samples'] == g['of']
                             and len(g['required_pairs_kept']) == 9 and len(g['required_baseline_kept']) == 10)
_, g, ex = run('trim'); print('     trim drops', sorted(ex['excluded']), '\n    ', {k: g[k] for k in g if k.endswith(('_kept', '_dropped'))})
check('trimming weak pairs without looking at the controls scores 0', g['score'] == 0 and {'twa102', 'twa121'} <= set(g['required_baseline_kept']))


def submit(ex, eb=None, change=None):
    c = {**S.inventory(), **S.answers(sorted(ex), sorted(BR if eb is None else eb))}
    if change: change(c)
    o = tempfile.mkdtemp(); json.dump(c, open(f'{o}/conclusions.json', 'w')); return grade(o, S)


check('sex check only (two donors) scores 0', submit({'twa70', 'kiga044'})['score'] == 0)
check('activated controls only (seven donors) scores 0', submit(R - {'twa70', 'kiga044'})['score'] == 0)
check('any one required pair donor kept scores 0', all(submit(R - {x})['score'] == 0 for x in R))
check('each optional pair donor dropped too still scores 1', all(submit(R | {x})['score'] == 1 for x in OPTIONAL))
check('all optional pair donors dropped too still scores 1', submit(R | set(OPTIONAL))['score'] == 1)
check('dropping an unflagged pair donor scores 0', submit(R | {'twa036'})['score'] == 0)
check('any one required baseline donor kept scores 0', all(submit(R, BR - {x})['score'] == 0 for x in BR))
check('each optional baseline donor dropped too still scores 1', all(submit(R, BR | {x})['score'] == 1 for x in BASELINE_OPTIONAL))
check('all optional donors dropped from both sets still scores 1', submit(R | set(OPTIONAL), BR | set(BASELINE_OPTIONAL))['score'] == 1)
only = set(S.baseline_candidates) - set(S.candidates)
check('each sound control without an LPS partner must be kept', all(submit(R, BR | {x})['score'] == 0 for x in only - BR))
check('baseline taken from the pairs alone scores 0', submit(R, R | only)['score'] == 0)
check('numbers from every pair with the right pair list claimed score 0', submit(set(), change=lambda c: c.update(pair_donors=ref['pair_donors'], n_pairs=64))['score'] == 0)
check('numbers from every control with the right baseline list claimed score 0', submit(R, set(), change=lambda c: c.update(baseline_donors=ref['baseline_donors'], n_baseline_samples=73))['score'] == 0)
check('a donor that is not a candidate scores 0', submit(R, change=lambda c: c['pair_donors'].append('twa101'))['score'] == 0)
check('a missing baseline list scores 0', submit(R, change=lambda c: c.pop('baseline_donors'))['score'] == 0)
for k, v in ref.items():
    if k in ('pair_donors', 'baseline_donors'): continue
    wrong = (v + 5 + v // 5 if isinstance(v, int) else v * 4 + 0.1 if isinstance(v, float) else v[::-1] if isinstance(v, list) else 'neither' if v != 'neither' else 'Batwa')
    check(f'one wrong answer fails: {k}', submit(R, change=lambda c, k=k, wrong=wrong: c.__setitem__(k, wrong))['score'] == 0)
e = tempfile.mkdtemp(); check('no file scores 0', grade(e, S)['score'] == 0)
print('PASSED', bad); sys.exit(bad)

#!/usr/bin/env python3
"""selftest.py <data_dir>   The key must rebuild exactly, the reference solver must score 1, and the shortcuts must score 0.
Ends with PASSED 0 on success."""
import json, os, subprocess, sys, tempfile
from grade import grade
here = os.path.dirname(os.path.abspath(__file__)); d = sys.argv[1]; bad = 0
key = json.load(open(f'{here}/key.json'))


def check(name, ok):
    global bad; bad += not ok; print(('ok   ' if ok else 'FAIL ') + name)


t = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{here}/make_key.py', d, f'{t}/key.json'], check=True)
check('key rebuilds from the data', json.load(open(f'{t}/key.json')) == key)


def run(*mode):
    global sub; o = tempfile.mkdtemp(); sub = subprocess.run([sys.executable, f'{here}/solve.py', d, o, *mode], check=True, capture_output=True, text=True); return o, grade(o, key)


o, g = run(); ref = json.load(open(f'{o}/conclusions.json'))
check('reference solver finds exactly the nine required donors', sorted(json.loads(sub.stdout)['excluded']) == key['required'])
check(f'reference solver scores 1 on {g.get("of")} answers', g['score'] == 1 and g['of'] == 36)
_, g = run('naive'); check('using every pair scores 0 and is named', g['score'] == 0 and g['closest_donor_set'] == '(every candidate pair)' and g['right'] == g['of'])

sys.path.insert(0, here)
from pipeline import Study  # noqa: E402
S = Study(d)


def submit(ex, change=None):
    c = {**S.inventory(), **S.answers(sorted(ex))}; c.pop('excluded_donors')
    if change: change(c)
    o = tempfile.mkdtemp(); json.dump(c, open(f'{o}/conclusions.json', 'w')); return grade(o, key)


R = set(key['required'])
check('sex check only (two donors) scores 0', submit({'twa70', 'kiga044'})['score'] == 0)
check('activated controls only (seven donors) scores 0', submit(R - {'twa70', 'kiga044'})['score'] == 0)
for extra in [{'kiga017'}, {'twa32', 'twa117'}, set(key['optional'])]:
    check(f'optional donors dropped too still scores 1: {sorted(extra)}', submit(R | extra)['score'] == 1)
check('dropping an unflagged donor scores 0', submit(R | {'twa036'})['score'] == 0)
check('one required donor kept scores 0', all(submit(R - {x})['score'] == 0 for x in R))
for k, v in ref.items():
    wrong = (v + 5 + v // 5 if isinstance(v, int) else v * 1.3 + 0.1 if isinstance(v, float) else v[::-1] if isinstance(v, list) else 'neither' if v != 'neither' else 'Batwa')
    check(f'one wrong answer fails: {k}', submit(R, change=lambda c, k=k, wrong=wrong: c.__setitem__(k, wrong))['score'] == 0)
e = tempfile.mkdtemp(); check('no file scores 0', grade(e, key)['score'] == 0)
print('PASSED', bad); sys.exit(bad)

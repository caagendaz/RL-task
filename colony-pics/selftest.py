#!/usr/bin/env python3
"""selftest.py <outline_dir>   the reference method, given the human outlines, scores 1; one film under the bar, the method without its motion step, and a missing file score 0."""
import copy, json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from grade import grade
K = json.load(open(f'{H}/key.json')); D = sys.argv[1]
def run(*a):
    with tempfile.TemporaryDirectory() as t: subprocess.run([sys.executable, f'{H}/solve.py', D, f'{t}/a.json', *a], check=True); return {f: {f'E{e}': f'S{a}' for e, a in v.items()} for f, v in json.load(open(f'{t}/a.json')).items()}
one = copy.deepcopy(K); bad = 0
for e in list(K['film_2'])[:int(.25 * len(K['film_2'])) + 1]: one['film_2'][e] = 0
for name, a, want in (('key', K, 1), ('reference method', run(), 1), ('film 2 just under 75%', one, 0), ('no motion step', run('--no-motion'), 0), ('no file', None, 0)):
    with tempfile.TemporaryDirectory() as t:
        if a: json.dump(a, open(f'{t}/conclusions.json', 'w'))
        r = grade(t, K)
    bad += r['score'] != want; print('ok  ' if r['score'] == want else 'FAIL', name, r['score'], [r[f]['share'] for f in K if f in r])
with tempfile.TemporaryDirectory() as t:   # a link to the key, a pipe and a missing folder score 0; a byte-order mark and spaces are accepted
    p = f'{t}/conclusions.json'; os.symlink(f'{H}/key.json', p); a = grade(t, K)['score']; os.remove(p); os.mkfifo(p); b = grade(t, K)['score']; os.remove(p); c = grade(f'{t}/none', K)['score']
    open(p, 'w', encoding='utf-8-sig').write(json.dumps({f: {e: f' {s} ' for e, s in v.items()} for f, v in K.items()})); d = grade(t, K)['score']; ok = (a, b, c, d) == (0, 0, 0, 1); bad += not ok; print('ok  ' if ok else 'FAIL', 'odd files', (a, b, c, d))
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

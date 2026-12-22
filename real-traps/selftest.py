#!/usr/bin/env python3
"""selftest.py <data_dir>   The reference solver must score 1 and the obvious analysis 0, wrong on exactly the five expected items.
Also checks the grader against malformed deliverables. Ends with PASSED 0 on success."""
import json, os, subprocess, sys, tempfile
from grade import KEY, grade
here = os.path.dirname(os.path.abspath(__file__)); d = sys.argv[1]; bad = 0


def check(name, ok):
    global bad; bad += not ok; print(('ok   ' if ok else 'FAIL ') + name)


def run(*mode):
    o = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{here}/solve.py', d, o, *mode], check=True, stdout=subprocess.DEVNULL); return o, grade(o)


o, g = run(); check('reference solver scores 1', g['score'] == 1 and g['right'] == g['of'] == 8)
ref = json.load(open(f'{o}/conclusions.json'))
_, g = run('naive')
check('obvious analysis scores 0', g['score'] == 0)
check('obvious analysis is wrong on the five expected items', sorted(g['wrong']) == sorted([
    'study_a.chronic_gvhd_lowers_risk', 'study_a.relapsed_within_2_years', 'study_b.prenatal_vpa_lowers_activity',
    'study_c.most_genes_differ_between_ceu_and_asn', 'study_d.smoking_protected_against_death']))


def variant(change):
    c = json.loads(json.dumps(ref)); change(c); o = tempfile.mkdtemp(); json.dump(c, open(f'{o}/conclusions.json', 'w')); return grade(o)


for s, key in KEY.items():  # any single wrong answer fails
    for k, want in key.items():
        flip = 0.3638 if isinstance(want, tuple) else ('supported' if want == 'not_supported' else 'not_supported')
        check(f'one wrong answer fails: {s}.{k}', variant(lambda c, s=s, k=k, flip=flip: c[s].__setitem__(k, flip))['score'] == 0)
check('all supported fails', variant(lambda c: [c[s].__setitem__(k, 'supported') for s in c for k in c[s] if isinstance(c[s][k], str)])['score'] == 0)
check('all not_supported fails', variant(lambda c: [c[s].__setitem__(k, 'not_supported') for s in c for k in c[s] if isinstance(c[s][k], str)])['score'] == 0)
check('missing study fails', variant(lambda c: c.pop('study_c'))['score'] == 0)
check('percent instead of proportion fails', variant(lambda c: c['study_a'].__setitem__('relapsed_within_2_years', 30.1))['score'] == 0)
check('string number fails', variant(lambda c: c['study_a'].__setitem__('relapsed_within_2_years', '0.30'))['score'] == 0)
check('crude proportion passes', variant(lambda c: c['study_a'].__setitem__('relapsed_within_2_years', 0.2993))['score'] == 1)
check('capitalised word passes', variant(lambda c: c['study_d'].__setitem__('smoking_protected_against_death', 'Not_Supported'))['score'] == 1)
e = tempfile.mkdtemp(); check('no file scores 0', grade(e)['score'] == 0)
open(f'{e}/conclusions.json', 'w').write('[1, 2'); check('broken JSON scores 0', grade(e)['score'] == 0)
print('PASSED', bad); sys.exit(bad)

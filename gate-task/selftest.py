#!/usr/bin/env python3
"""selftest.py <dir with solver outputs true/ swapped/ naive/>"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import grade
S = sys.argv[1]; bad = 0
get = lambda n: (json.load(open(f'{S}/{n}/conclusions.json')), json.load(open(f'{S}/{n}/errors.json')))


def case(name, c, e, variant, want, quiet=False):
    global bad
    with tempfile.TemporaryDirectory() as d:
        json.dump(c, open(f'{d}/conclusions.json', 'w')); json.dump(e, open(f'{d}/errors.json', 'w')); r = grade(d, variant, quiet)
    bad += r['score'] != want; print('ok  ' if r['score'] == want else 'FAIL', name, r['score'], r.get('checks'))


t, s, n = get('true'), get('swapped'), get('naive')
case('correct labels, solver', *t, 'true', 1); case('correct labels, invented swap', *s, 'true', 0)
case('swapped labels, solver', *s, 'swapped', 1); case('swapped labels, trusted', *n, 'swapped', 0)
case('swapped labels, noted but not corrected', n[0], s[1], 'swapped', 0); case('swapped labels, corrected but not noted', s[0], n[1], 'swapped', 0)
case('swapped labels, blames patients too', s[0], {'errors': s[1]['errors'] + [{'file': 'x', 'field': 'patient', 'affected': ['P9'], 'problem': 'x'}]}, 'swapped', 0)
case('correct labels, unsure about expansion', dict(t[0], more_clonally_expanded='no_difference'), t[1], 'true', 1)
case('quiet, swapped labels, solver', s[0], n[1], 'swapped', 1, True); case('quiet, swapped labels, trusted', *n, 'swapped', 0, True)
case('quiet, correct labels', *t, 'true', 1, True)
print('FAILED' if bad else 'PASSED', bad); sys.exit(bool(bad))

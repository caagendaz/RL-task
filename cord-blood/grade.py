#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if every part is right; exit 70 means no score."""
import csv, json, os, sys
from itertools import combinations
MAX_NULL, MIN_SEX, MAX_SEX = 100, .9, 30000   # sites allowed where the data show none; share of the firm girl/boy sites needed, and the longest list allowed


def grade(out, key):
    try:
        rows = {r['sample'].strip(): r for r in csv.DictReader(open(f'{out}/babies.csv'))}; n = list(key['baby']); mine = {s: rows[s]['baby'].strip() for s in n}
        pairs = lambda m: {p for p in combinations(n, 2) if m[p[0]] == m[p[1]] and m[p[0]] != ''}
        a, b = pairs(key['baby']), pairs(mine); wrong_sex = sum((rows[s]['sex'].strip().lower() == 'girl') != bool(key['girl'][s]) for s in n)
        con = json.load(open(f'{out}/conclusions.json')); lists = {c: {r['site'].strip() for r in csv.DictReader(open(f'{out}/{c}.csv'))} for c in [*key['null'], 'girls_v_boys']}
        share = len(lists['girls_v_boys'] & set(key['girls_v_boys'])) / len(key['girls_v_boys'])
        r = {'babies': {'missed_or_wrong_pairs': len(a ^ b), 'of': len(a), 'pass': len(a ^ b) <= 4}, 'sex': {'wrong': wrong_sex, 'of': len(n), 'pass': wrong_sex <= 4},
             **{c: {'sites': len(lists[c]), 'conclusion': con[c], 'pass': len(lists[c]) <= MAX_NULL and con[c] == 'not supported'} for c in key['null']},
             'girls_v_boys': {'sites': len(lists['girls_v_boys']), 'firm_sites_found': round(share, 3), 'conclusion': con['girls_v_boys'], 'pass': share >= MIN_SEX and len(lists['girls_v_boys']) <= MAX_SEX and con['girls_v_boys'] == 'supported'}}
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    return {'score': int(all(x['pass'] for x in r.values())), **r}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key.json'))))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

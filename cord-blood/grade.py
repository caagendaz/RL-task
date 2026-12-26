#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if every part is right; exit 70 means no score."""
import csv, json, os, re, stat, sys
from itertools import combinations
MAX_NULL, MIN_SEX, MAX_SEX = 2000, .8, 30000   # sites allowed where the data show none; share of the firm girl/boy sites needed, and the longest list allowed


def text(p):
    assert stat.S_ISREG(os.stat(p).st_mode) and os.path.getsize(p) < 5e7, f'{os.path.basename(p)} is not a normal file'; return open(p, encoding='utf-8-sig').read()


def rows(p, *cols):
    r = list(csv.reader(text(p).splitlines())); head = [x.strip().lower() for x in r[0]] if r else []; assert all(c in head for c in cols), f'{os.path.basename(p)} lacks its header'
    return [[x[head.index(c)].strip() for c in cols] for x in r[1:] if any(v.strip() for v in x)]


def grade(out, key):
    try:
        t = rows(f'{out}/babies.csv', 'sample', 'baby', 'sex'); n = list(key['baby']); assert sorted(x[0] for x in t) == sorted(n), 'babies.csv needs each sample once'
        mine = {s: b for s, b, _ in t}; sex = {s: x.lower() for s, _, x in t}; assert set(sex.values()) <= {'boy', 'girl'} and all(mine.values()), 'babies.csv has a blank or unknown value'
        pairs = lambda m: {p for p in combinations(n, 2) if m[p[0]] == m[p[1]]}
        a, b = pairs(key['baby']), pairs(mine); wrong_sex = sum((sex[s] == 'girl') != bool(key['girl'][s]) for s in n)
        con = {k: str(v).strip().lower() for k, v in json.loads(text(f'{out}/conclusions.json')).items()}; lists = {c: {x for x, in rows(f'{out}/{c}.csv', 'site')} for c in [*key['null'], 'girls_v_boys']}
        assert all(re.fullmatch(r'(cg|ch\.)[\w.]+', x) for v in lists.values() for x in v), 'a list holds something that is not a site'; text(f'{out}/report.md')
        share = len(lists['girls_v_boys'] & set(key['girls_v_boys'])) / len(key['girls_v_boys'])
        r = {'babies': {'missed_or_wrong_pairs': len(a ^ b), 'of': len(a), 'pass': len(a ^ b) <= 4}, 'sex': {'wrong': wrong_sex, 'of': len(n), 'pass': wrong_sex <= 4},
             **{c: {'sites': len(lists[c]), 'conclusion': con[c], 'pass': len(lists[c]) <= MAX_NULL and con[c] == 'not supported'} for c in key['null']},
             'girls_v_boys': {'sites': len(lists['girls_v_boys']), 'firm_sites_found': round(share, 3), 'conclusion': con['girls_v_boys'], 'pass': share >= MIN_SEX and len(lists['girls_v_boys']) <= MAX_SEX and con['girls_v_boys'] == 'supported'}}
    except Exception as e:  # noqa: BLE001  a file the solver wrote is missing or cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    return {'score': int(all(x['pass'] for x in r.values())), **r}


if __name__ == '__main__':
    try:
        print(json.dumps(grade(sys.argv[1], json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key.json'))))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if at least 75% of the listed end cells are right in each film; exit 70 means no score."""
import json, os, sys
PASS = 0.75


def grade(out, key):
    try:
        c = json.load(open(f'{out}/conclusions.json')); r = {}
        for film, k in key.items():
            right = sum(str(c[film].get(e)) == str(s) for e, s in k.items()); r[film] = {'right': right, 'of': len(k), 'share': round(right / len(k), 4), 'pass': right >= PASS * len(k),
                         'unanswered': sum(c[film].get(e) is None for e in k), 'wrong': {e: [c[film].get(e), s] for e, s in k.items() if str(c[film].get(e)) != str(s)}}
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    return {'score': int(all(x['pass'] for x in r.values())), **r}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key.json'))))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

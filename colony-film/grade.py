#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 if at least 98% of the keyed end cells have the right ancestor; exit 70 means no score."""
import json, os, sys
PASS = 0.98


def grade(out, key):
    try:
        c = json.load(open(f'{out}/conclusions.json')); right = sum(c[e] == s for e, s in key.items()); absent = sum(e not in c or c[e] is None for e in key)
    except KeyError as e: return {'score': 0, 'category': 'bad_deliverable', 'detail': f'no entry for {e}'}
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    return {'score': int(right >= PASS * len(key)), 'right': right, 'of': len(key), 'share': round(right / len(key), 4), 'unanswered': absent,
            'wrong': {e: [c[e], s] for e, s in key.items() if c[e] != s}}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key.json'))))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

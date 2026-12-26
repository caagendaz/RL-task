#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object with the share of end cells whose ancestor is right in each film. This is a probe, so there is no pass mark."""
import json, os, sys
GAP = {'film_1': 2, 'film_2': 5, 'film_3': 10, 'film_4': 20, 'film_5': 40}


def grade(out, key):
    try:
        c = json.load(open(f'{out}/conclusions.json')); r = {}
        for f, k in key.items():
            a = c.get(f) or {}; right = sum(a.get(e) == s for e, s in k.items()); r[f] = {'minutes_between_frames': GAP[f], 'right': right, 'of': len(k), 'share': round(right / len(k), 4), 'unanswered': sum(a.get(e) is None for e in k)}
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    return r


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key.json'))))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

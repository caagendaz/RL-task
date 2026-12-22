#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if every end cell has the right ancestor and birth frame (within 1 frame);
exit 70 means no score."""
import json, os, sys


def grade(out, key):
    try:
        c = json.load(open(f'{out}/conclusions.json')); wrong = {}; n = 0; anc = 0
        for film, cells in key.items():
            for e, k in cells.items():
                a, b = c[film][e]['ancestor'], c[film][e]['born_frame']; n += 1; anc += a == k['ancestor']
                if a != k['ancestor'] or (b is None) != (k['born_frame'] is None) or (b is not None and abs(int(b) - k['born_frame']) > 1): wrong[f'{film}.{e}'] = {'answer': [a, b], 'truth': [k['ancestor'], k['born_frame']]}
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    return {'score': int(not wrong), 'cells_right': n - len(wrong), 'ancestors_right': anc, 'of': n, 'wrong': wrong}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1], json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key.json'))))))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

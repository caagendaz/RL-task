#!/usr/bin/env python3
"""grade.py <output_dir>   prints one JSON object. Score 1 only if every answer matches the simulated history; exit 70 means no score.
Purity is reported and not scored."""
import json, os, sys
T, D, C = 'before_doubling', 'after_doubling_all_cells', 'subclonal'
DRIVERS = {  # timing, nearest earlier subclonal driver on the same lineage, samples whose cells later lost it
    'APC': (T, None, []), 'TP53': (T, None, []), 'KRAS': (T, None, []), 'SMAD4': (D, None, []), 'PIK3CA': (D, None, ['liver', 'lung']),
    'ARID1A': (C, 'trunk', []), 'FBXW7': (C, 'ARID1A', []), 'PTEN': (C, 'ARID1A', ['liver', 'lung']), 'NF1': (C, 'trunk', []), 'RB1': (C, 'NF1', []),
    'CDKN2A': (C, 'PTEN', []), 'ATM': (C, 'CDKN2A', []), 'BRCA2': (C, 'ATM', []), 'KMT2D': (C, 'RB1', [])}
METS = {'liver': (1, 'primary'), 'lung': (1, 'liver'), 'node': (2, 'primary')}
LOSSES = {'4q': 'single', '9p': 'independent', '13q': 'independent'}
PURITY = {'primary_1': .62, 'primary_2': .46, 'primary_3': .71, 'liver': .55, 'lung': .33, 'node': .50}


def grade(out):
    try:
        c = json.load(open(f'{out}/conclusions.json')); got, want = {}, {'genome_doubling': True}
        got['genome_doubling'] = c['genome_doubling']
        for g, (t, p, l) in DRIVERS.items():
            d = c['drivers'][g]; want.update({f'{g}.timing': t, f'{g}.lost_in': l}); got.update({f'{g}.timing': d['timing'], f'{g}.lost_in': sorted(d['lost_in'])})
            if t == C: want[f'{g}.parent'] = p; got[f'{g}.parent'] = d['parent']
        for m, (n, s) in METS.items():
            want.update({f'{m}.founding_clones': n, f'{m}.source': s}); got.update({f'{m}.founding_clones': int(c['metastases'][m]['founding_clones']), f'{m}.source': c['metastases'][m]['source']})
        for k, v in LOSSES.items(): want[f'loss_{k}'] = v; got[f'loss_{k}'] = c['losses'][k]
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return {'score': 0, 'category': 'bad_deliverable', 'detail': repr(e)[:300]}
    wrong = {k: {'answer': got[k], 'truth': v} for k, v in want.items() if got[k] != v}
    try: pur = {s: round(float(c['purity'][s]) - v, 3) for s, v in PURITY.items()}
    except Exception: pur = None  # noqa: BLE001
    return {'score': int(not wrong), 'correct': len(want) - len(wrong), 'of': len(want), 'wrong': wrong, 'purity_error': pur}


if __name__ == '__main__':
    try:
        assert os.path.isdir(sys.argv[1]); print(json.dumps(grade(sys.argv[1])))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)

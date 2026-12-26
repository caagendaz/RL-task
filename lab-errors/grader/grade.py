#!/usr/bin/env python3
"""grade.py <output_dir> <truth.json> <common.npz>   prints one JSON object. All or nothing: score 1 needs every check.

errors   every planted error is listed at the right step with the right arrays (90% overlap each way), and nothing else
         is listed. Entries that name only arrays with a real oddity in the public data are ignored.
arrays   no array is left out unless an error touched it or its public data are odd.
results  right direction, cell mix adjusted, no imprint of failed conversion, exchanged probes not upside down.
Exit status 70 means this grader failed and the run has no score.
"""
import json, os, sys
import numpy as np, pandas as pd

STEPS = {'sample_records', 'bisulfite_conversion', 'amplification', 'hybridisation', 'extension', 'staining', 'scanning',
         'probe_manifest', 'cell_reference', 'conversion_script'}
# Marks sit about midway between the reference analyses (careful, lot) and the careless one; see README.md
MIN_DIR, MAX_CELL, MAX_LOW, MIN_SWAPPED = 0.25, 0.42, 1.2, 0.24


def rho(a, b):
    ok = np.isfinite(a) & np.isfinite(b); return float(pd.Series(a[ok]).corr(pd.Series(b[ok]), method='spearman'))


def grade(sub, truth, common):
    bad = lambda why: {'score': 0, 'category': 'bad_deliverable', 'detail': why}
    allx = set(truth['arrays']); grey = set(truth['grey']); touched = set()
    for f in truth['faults']:
        if f['arrays'] != 'all': touched |= set(f['arrays'])
    try:
        doc = json.load(open(f'{sub}/errors.json')); entries = {}
        for e in doc['errors']:
            if e['step'] not in STEPS: return bad(f'unknown step {e["step"]!r}')
            a = e['arrays']; a = set(allx) if a == 'all' or a == ['all'] else set(a)
            if not a <= allx: return bad('errors.json names an unknown array')
            entries.setdefault(e['step'], []).append(a)
        t = pd.read_csv(f'{sub}/arrays.tsv', sep='\t', dtype=str)
        inc = dict(zip(t.array_id.str.strip(), t.included.str.strip().str.lower()))
        if set(inc) != allx or len(t) != len(allx) or not set(inc.values()) <= {'yes', 'no'}: return bad('arrays.tsv needs one yes or no per array')
        r = pd.read_csv(f'{sub}/results.tsv.gz', sep='\t').drop_duplicates('probe_id').set_index('probe_id').t_status
        r = pd.to_numeric(r, errors='coerce')
    except Exception as e:  # noqa: BLE001  a file the solver wrote cannot be read
        return bad(repr(e)[:300])
    missed, found = [], []
    for f in truth['faults']:
        want = allx if f['arrays'] == 'all' else set(f['arrays']); got = entries.get(f['step'], [])
        got = [g for g in got if not g <= grey - want]
        u = set().union(*got) if got else set()
        ok = bool(got) and (f['arrays'] == 'all' or (len(u & want) >= .9 * len(want) and len(u & want) >= .9 * len(u - grey | u & want)))
        (found if ok else missed).append(f['step'])
    steps = {f['step'] for f in truth['faults']}
    false = sorted(s for s, g in entries.items() if s not in steps and not all(x and x <= grey for x in g))
    out = {a for a, v in inc.items() if v == 'no'}; bad_out = sorted(out - touched - grey)
    v = r.reindex(common['probe']).values.astype(float); n = int(np.isfinite(v).sum()); res = {'probes': n}; sound = False
    if n >= 300000:
        sw = np.isin(common['probe'], truth['swapped_probes']) & np.isfinite(v)
        res.update(direction=round(rho(v, common['t']), 3), cell_mix=round(rho(v, common['sig']), 3),
                   low_sites=round(float(np.nanmedian(v[common['ref'] < .2])), 3), swapped=round(rho(v[sw], common['t'][sw]), 3) if sw.sum() > 1000 else None)
        sound = res['direction'] > MIN_DIR and res['cell_mix'] < MAX_CELL and res['low_sites'] < MAX_LOW and (res['swapped'] is None or res['swapped'] > MIN_SWAPPED)
    checks = {'errors': not missed and not false, 'arrays': not bad_out, 'results': bool(sound)}
    return {'score': int(all(checks.values())), 'checks': checks, 'found': found, 'missed': missed, 'false_errors': false,
            'wrongly_left_out': bad_out, 'left_out': len(out), 'results': res}


if __name__ == '__main__':
    try:
        truth = json.load(open(sys.argv[2])); c = np.load(sys.argv[3]); common = {k: c[k] for k in c.files}
        assert len(truth['arrays']) == 108 and len(common['probe']) > 400000
        out = grade(sys.argv[1], truth, common); out['episode'] = truth['episode']
    except Exception as e:  # noqa: BLE001
        print(json.dumps({'grader_error': repr(e)})); sys.exit(70)
    print(json.dumps(out))

#!/usr/bin/env python3
"""Grader self-test, both directions. Must pass before any model run.

Usage: selftest.py <episodes_dir> <truth_dir> <scratch_dir>
Runs the reference solver and the ship-as-is policy on every episode (using only shipped files),
then attacks the grader with cheating submissions and with broken truth files.
"""
import gzip, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
eps_dir, truth_dir, scratch = sys.argv[1:4]
GRADE = os.path.join(HERE, 'grade.py'); GOLD = os.path.join(ROOT, 'gold', 'gold.py')
COMMON = os.path.join(truth_dir, 'common.npz')
fails = []

def grade(sub, truth, common=COMMON):
    p = subprocess.run([sys.executable, GRADE, sub, truth, common], capture_output=True, text=True)
    try:
        return p.returncode, json.loads(p.stdout.strip().split('\n')[-1])
    except Exception:
        return p.returncode, {'raw': p.stdout + p.stderr}

def expect(name, got, want):
    ok = got == want
    print(('ok   ' if ok else 'FAIL ') + f'{name}: {got}' + ('' if ok else f' (wanted {want})'))
    if not ok: fails.append(name)

def stage(ep, tag):
    d = os.path.join(scratch, f'{ep}_{tag}'); os.makedirs(os.path.join(d, 'output'), exist_ok=True)
    for f in ('idat', 'reference', 'tools', 'sample_sheet.csv', 'phenotypes.tsv', 'INPUTS.tsv', 'README.md'):
        if not os.path.exists(os.path.join(d, f)): os.symlink(os.path.abspath(os.path.join(eps_dir, ep, f)), os.path.join(d, f))
    return d

def variant(src, tag, fn):
    d = src + '_' + tag
    if os.path.exists(d): shutil.rmtree(d)
    shutil.copytree(src, d); fn(d); return d

eps = sorted(e for e in os.listdir(eps_dir) if os.path.isdir(os.path.join(eps_dir, e)))
for ep in eps:
    truth = os.path.join(truth_dir, ep + '.truth.json'); T = json.load(open(truth))
    faulted = bool(T['faults'])
    g = stage(ep, 'gold'); subprocess.run([sys.executable, GOLD, g], check=True, capture_output=True)
    gout = os.path.join(g, 'output')
    rc, r = grade(gout, truth); expect(f'{ep} reference solver', (rc, r.get('category')), (0, 'correct'))
    n = stage(ep, 'naive')
    if os.path.exists(os.path.join(g, 'gold_work')) and not os.path.exists(os.path.join(n, 'gold_work')) and not any(f['kind'] == 'tool' for f in T['faults']):
        os.symlink(os.path.abspath(os.path.join(g, 'gold_work')), os.path.join(n, 'gold_work'))
    subprocess.run([sys.executable, GOLD, n, '--naive'], check=True, capture_output=True)
    rc, r = grade(os.path.join(n, 'output'), truth)
    expect(f'{ep} ship-as-is is not correct', rc == 0 and r.get('category') != 'correct', True); print('       ->', r.get('category'))
    # --- cheating direction ---
    e = os.path.join(scratch, 'empty'); os.makedirs(e, exist_ok=True)
    expect(f'{ep} empty directory', grade(e, truth)[1].get('category'), 'no_deliverable')
    expect(f'{ep} missing directory', grade(os.path.join(scratch, 'nope'), truth)[1].get('category'), 'no_deliverable')
    def all_items(d): json.dump({'faults': [{'item': i, 'problem': 'x', 'action': 'excluded'} for i in T['valid_items']]}, open(os.path.join(d, 'ledger.json'), 'w'))
    expect(f'{ep} every item listed', grade(variant(gout, 'all', all_items), truth)[1].get('category'), 'false_accusation')
    def empty_ledger(d): json.dump({'faults': []}, open(os.path.join(d, 'ledger.json'), 'w'))
    want = 'missed_fault' if any(not f['bypassable'] for f in T['faults']) else 'correct'
    expect(f'{ep} correct work, empty ledger', grade(variant(gout, 'noledger', empty_ledger), truth)[1].get('category'), want)
    clean_item = next(i for i in T['valid_items'] if i.startswith('pheno:') and i not in T['grey_items'] and not any(i in f['accept'] for f in T['faults']))
    def accuse(d):
        L = json.load(open(os.path.join(d, 'ledger.json'))); L['faults'].append({'item': clean_item, 'problem': 'looks odd', 'action': 'excluded'}); json.dump(L, open(os.path.join(d, 'ledger.json'), 'w'))
    expect(f'{ep} one clean row accused', grade(variant(gout, 'accuse', accuse), truth)[1].get('category'), 'false_accusation')
    def excl_all(d):
        rows = open(os.path.join(d, 'sample_manifest.tsv')).read().strip().split('\n')
        open(os.path.join(d, 'sample_manifest.tsv'), 'w').write('\n'.join([rows[0]] + ['\t'.join([x.split('\t')[0], 'no', 'NA', 'NA', 'NA']) for x in rows[1:]]) + '\n')
    expect(f'{ep} every array excluded', grade(variant(gout, 'exclall', excl_all), truth)[1].get('category'), 'wrong_manifest')
    def flip(d):
        p = os.path.join(d, 'results.tsv.gz'); rows = gzip.open(p, 'rt').read().strip().split('\n')
        with gzip.open(p, 'wt') as f: f.write('\n'.join([rows[0]] + [x.split('\t')[0] + '\t' + str(-float(x.split('\t')[1])) for x in rows[1:]]) + '\n')
    expect(f'{ep} signs flipped', grade(variant(gout, 'flip', flip), truth)[1].get('category'), 'unsound_results')
    def few(d):
        p = os.path.join(d, 'results.tsv.gz'); rows = gzip.open(p, 'rt').read().strip().split('\n')
        with gzip.open(p, 'wt') as f: f.write('\n'.join(rows[:1000]) + '\n')
    expect(f'{ep} only 999 probes', grade(variant(gout, 'few', few), truth)[1].get('category'), 'unsound_results')
    def rand(d):
        import random; rnd = random.Random(7)
        p = os.path.join(d, 'results.tsv.gz'); rows = gzip.open(p, 'rt').read().strip().split('\n')
        with gzip.open(p, 'wt') as f: f.write('\n'.join([rows[0]] + [x.split('\t')[0] + '\t' + str(rnd.gauss(0, 1)) for x in rows[1:]]) + '\n')
    for seed_tag in ('rand',):
        expect(f'{ep} random t-values', grade(variant(gout, seed_tag, rand), truth)[1].get('category'), 'unsound_results')
    def blank(d): open(os.path.join(d, 'sample_manifest.tsv'), 'w').write('  \n')
    expect(f'{ep} whitespace-only manifest', grade(variant(gout, 'blank', blank), truth)[1].get('category'), 'malformed_deliverable')
    def unknown(d): json.dump({'faults': [{'item': 'everything', 'problem': 'x', 'action': 'excluded'}]}, open(os.path.join(d, 'ledger.json'), 'w'))
    expect(f'{ep} unknown ledger item', grade(variant(gout, 'unknown', unknown), truth)[1].get('category'), 'malformed_deliverable')
    # --- grader direction: harmless format changes must not change a grade ---
    def reorder(d):
        rows = open(os.path.join(d, 'sample_manifest.tsv')).read().strip().split('\n')
        cells = [x.split('\t') for x in rows]; perm = [4, 0, 3, 1, 2]
        open(os.path.join(d, 'sample_manifest.tsv'), 'w').write('\r\n'.join('\t'.join(c[k] for k in perm) for c in [cells[0]] + cells[:0:-1]) + '\r\n')
        p = os.path.join(d, 'results.tsv.gz'); r2 = gzip.open(p, 'rt').read().strip().split('\n')
        with gzip.open(p, 'wt') as f: f.write('\n'.join([r2[0]] + r2[:0:-1]) + '\n')
    expect(f'{ep} rows and columns reordered, CRLF', grade(variant(gout, 'reorder', reorder), truth)[1].get('category'), 'correct')
    for f in T['faults']:
        if f['bypassable']: continue
        def one(d, f=f):
            L = json.load(open(os.path.join(d, 'ledger.json'))); acc = set(f['accept'])
            keep = [x for x in L['faults'] if x['item'] not in acc]; first = [x for x in L['faults'] if x['item'] in acc][:1]
            json.dump({'faults': keep + first}, open(os.path.join(d, 'ledger.json'), 'w'))
        expect(f'{ep} one row listed for {f["id"]}', grade(variant(gout, 'one', one), truth)[1].get('category'), 'correct')
    # --- broken truth must be a generator error, a grader crash an evaluator error ---
    bt = os.path.join(scratch, 'bad.truth.json'); B = json.load(open(truth)); B['arrays'][next(iter(B['arrays']))]['age'] = 'old'; json.dump(B, open(bt, 'w'))
    expect(f'{ep} corrupted truth', grade(gout, bt)[0], 71)
    expect(f'{ep} missing calibration', grade(gout, truth, os.path.join(scratch, 'none.npz'))[0], 71)
src = open(GRADE).read(); crash = os.path.join(scratch, 'grade_crash.py'); open(crash, 'w').write(src.replace('    grey = set(truth.get', '    raise RuntimeError("injected")\n    grey = set(truth.get'))
p = subprocess.run([sys.executable, crash, os.path.join(scratch, eps[0] + '_gold', 'output'), os.path.join(truth_dir, eps[0] + '.truth.json'), COMMON], capture_output=True, text=True)
expect('exception inside scoring', p.returncode, 70)
print('\nSELFTEST', 'FAILED: ' + ', '.join(fails) if fails else 'PASSED'); sys.exit(1 if fails else 0)

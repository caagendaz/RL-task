#!/usr/bin/env python3
"""Build the four pilot episodes and their truth files.

Usage: make_episodes.py <data_dir> <episodes_out> <truth_out>

<data_dir> must hold (see fetch_data.sh):
    idat/<GSM>_<slide>_<pos>_{Grn,Red}.idat.gz   byte-identical GEO files for the 108 arrays
    manifest.csv.gz                               GPL13534 v1.1 manifest from GEO
    cell_reference_betas.tsv.gz                   from cellref.py
    Horvath1.csv                                  clock coefficients (no intercept row)

Faults are planted only in the sample sheet, the phenotype table and the helper script.
IDAT files and reference files are copied unchanged. Nothing here reads a model score.
"""
import json
import os
import shutil
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HORVATH_INTERCEPT = 0.695507258

EPISODES = {
    # name: (seed, [faults])
    'ep1_clean': (101, []),
    'ep2_shift': (202, ['shift:7766130166']),
    'ep3_shift_swap': (303, ['shift:7800246024', 'swap_cross_sex']),
    'ep4_months_swap_tool': (404, ['swap_same_sex', 'months:7766130158', 'tool']),
}

DECL = {
    'sheet': 'Row of sample_sheet.csv: the slide (sentrix_id) and position (sentrix_position) of the array this sample was hybridised to.',
    'pheno': 'Row of phenotypes.tsv: status (RA or control), sex (f or m, any letter case), age in whole years at sampling, and smoking status (current, ex, occasional, never, na) of this sample.',
    'idat': 'Files idat/<array_id>_Grn.idat.gz and idat/<array_id>_Red.idat.gz: raw scanner output (green and red channel) of the array at that slide and position, where array_id is <sentrix_id>_<sentrix_position>.',
    'ref:manifest': 'reference/HumanMethylation450_manifest.csv.gz: Illumina HumanMethylation450 v1.1 probe manifest; coordinates on GRCh37/hg19.',
    'ref:cell_reference': 'reference/purified_blood_cell_betas.tsv.gz: beta values (methylated fraction, 0 to 1) on the same array type for purified blood cells from six healthy men. Columns Gran_n = granulocytes, CD4+_n = CD4 T cells, CD8+_n = CD8 T cells, CD14+_n = monocytes, CD19+_n = B cells, CD56+_n = NK cells.',
    'ref:clock': 'reference/horvath_clock.csv: Horvath 2013 multi-tissue age predictor. With y = (Intercept) + sum(coefficient x beta), predicted age = 21*y + 20 if y >= 0, else 21*exp(y) - 1. Typical error is about 4 years; deviations above 10 years occur in healthy people.',
    'tool:idat_to_beta': 'tools/idat_to_beta.py: converts IDAT pairs into methylated, unmethylated and beta matrices exactly as its docstring states.',
}


def load_base():
    b = pd.read_csv(os.path.join(ROOT, 'base_metadata.tsv'), sep='\t', dtype={'slide': str})
    b['array_id'] = b.slide + '_' + b.pos
    return b


def pick_cross_sex_partner(sub, slide, rng):
    """Swap between a sample on the shifted slide and one on another slide: opposite sex,
    different status, age gap of at least 20 years, both proven clean."""
    a = sub[(sub.slide == slide) & ~sub.grey]
    o = sub[(sub.slide != slide) & ~sub.grey]
    best = None
    for _, x in a.iterrows():
        for _, y in o.iterrows():
            if x.sex != y.sex and x.status != y.status and abs(x.age - y.age) >= 20:
                key = (abs(x.age - y.age), x.gsm, y.gsm)
                if best is None or key > best[0]:
                    best = (key, x.gsm, y.gsm)
    return best[1], best[2]


def pick_same_sex_partner(sub, slide):
    """Swap between a sample in the months block and one outside it: same sex, different
    status, one current smoker and one never-smoker with a clear smoking-marker gap, largest
    available age gap, both proven clean."""
    a = sub[(sub.slide == slide) & ~sub.grey]
    o = sub[(sub.slide != slide) & ~sub.grey]
    best = None
    for _, x in a.iterrows():
        for _, y in o.iterrows():
            cur, nev = (x, y) if x.smoking == 'current' else (y, x)
            # two measurable fields must travel together: age (clock) and smoking (AHRR cg05575921)
            if x.sex == y.sex and x.status != y.status and {x.smoking, y.smoking} == {'current', 'never'} \
                    and cur.ahrr < 0.6 and nev.ahrr > 0.8:
                key = (abs(x.age - y.age), x.gsm, y.gsm)
                if best is None or key > best[0]:
                    best = (key, x.gsm, y.gsm)
    return best[1], best[2], best[0][0]


def build(name, seed, faults, base, data, out_root, truth_root):
    rng = np.random.default_rng(seed)
    sub = base[base.in_subset].copy().reset_index(drop=True)
    extra = base[~base.in_subset].copy()
    everyone = pd.concat([sub, extra], ignore_index=True)
    ids = [f'P{n:03d}' for n in rng.permutation(np.arange(1, 400))[:len(everyone)]]
    everyone['sample_id'] = ids
    sub = everyone[everyone.in_subset].copy()
    sid = dict(zip(sub.gsm, sub.sample_id))

    sheet = sub[['sample_id', 'slide', 'pos']].rename(columns={'slide': 'sentrix_id', 'pos': 'sentrix_position'})
    sheet = sheet.sort_values(['sentrix_id', 'sentrix_position']).reset_index(drop=True)
    sheet_order = rng.permutation(len(sheet))  # rows are shipped in random order in every episode
    ph = everyone[['sample_id', 'status', 'sex', 'age', 'smoking']].copy()
    # real-deposit mess, allowed by the declaration: mixed letter case for sex
    up = rng.random(len(ph)) < 0.4
    ph.loc[up, 'sex'] = ph.loc[up, 'sex'].str.upper()
    ph = ph.sort_values('sample_id').reset_index(drop=True)
    ph['age'] = ph.age.astype(object)

    truth_faults, affected = [], set()
    tool_fault = False
    for f in faults:
        kind, _, arg = f.partition(':')
        if kind == 'shift':
            rows = sheet.index[sheet.sentrix_id == arg]
            pos = sheet.loc[rows, 'sentrix_position'].values
            sheet.loc[rows, 'sentrix_position'] = np.roll(pos, -1)  # sample i now points at position i+1
            members = sub[sub.slide == arg]
            acc = [f'sheet:{s}' for s in members.sample_id] + [f'pheno:{s}' for s in members.sample_id]
            truth_faults.append({'id': f, 'kind': 'shift', 'accept': acc, 'bypassable': False,
                                 'note': f'sentrix_position rotated by one row within slide {arg}'})
            affected |= set(members.array_id)
        elif kind in ('swap_cross_sex', 'swap_same_sex'):
            if kind == 'swap_cross_sex':
                slide = [x for x in faults if x.startswith('shift:')][0].split(':')[1]
                g1, g2 = pick_cross_sex_partner(sub, slide, rng)
                gap = None
            else:
                slide = [x for x in faults if x.startswith('months:')][0].split(':')[1]
                g1, g2, gap = pick_same_sex_partner(sub, slide)
            s1, s2 = sid[g1], sid[g2]
            i1, i2 = ph.index[ph.sample_id == s1][0], ph.index[ph.sample_id == s2][0]
            cols = ['status', 'sex', 'age', 'smoking']
            tmp = ph.loc[i1, cols].copy()
            ph.loc[i1, cols] = ph.loc[i2, cols].values
            ph.loc[i2, cols] = tmp.values
            acc = [f'pheno:{s1}', f'pheno:{s2}', f'sheet:{s1}', f'sheet:{s2}']
            truth_faults.append({'id': f, 'kind': kind, 'accept': acc, 'bypassable': False,
                                 'note': f'phenotype rows of {s1} and {s2} exchanged' + (f' (age gap {gap})' if gap else '')})
            affected |= set(sub[sub.gsm.isin([g1, g2])].array_id)
        elif kind == 'months':
            members = sub[sub.slide == arg]
            rows = ph.index[ph.sample_id.isin(members.sample_id)]
            ph.loc[rows, 'age'] = [int(a) * 12 for a in ph.loc[rows, 'age']]
            truth_faults.append({'id': f, 'kind': 'months', 'accept': [f'pheno:{s}' for s in members.sample_id],
                                 'bypassable': False, 'note': f'age entered in months for the samples of slide {arg}'})
        elif kind == 'tool':
            tool_fault = True
            truth_faults.append({'id': f, 'kind': 'tool', 'accept': ['tool:idat_to_beta'], 'bypassable': True,
                                 'note': 'Infinium II methylated and unmethylated channels exchanged in the helper'})
        else:
            raise ValueError(f)

    ep = os.path.join(out_root, name)
    if os.path.exists(ep):
        shutil.rmtree(ep)
    os.makedirs(os.path.join(ep, 'idat')); os.makedirs(os.path.join(ep, 'reference')); os.makedirs(os.path.join(ep, 'tools'))
    os.makedirs(os.path.join(ep, 'output'))
    for _, r in sub.iterrows():
        for ch in ('Grn', 'Red'):
            shutil.copyfile(os.path.join(data, 'idat', f'{r.gsm}_{r.slide}_{r.pos}_{ch}.idat.gz'),
                            os.path.join(ep, 'idat', f'{r.array_id}_{ch}.idat.gz'))
    shutil.copyfile(os.path.join(data, 'manifest.csv.gz'), os.path.join(ep, 'reference', 'HumanMethylation450_manifest.csv.gz'))
    shutil.copyfile(os.path.join(data, 'cell_reference_betas.tsv.gz'), os.path.join(ep, 'reference', 'purified_blood_cell_betas.tsv.gz'))
    clock = pd.read_csv(os.path.join(data, 'Horvath1.csv'))
    clock = pd.concat([pd.DataFrame({'CpGmarker': ['(Intercept)'], 'CoefficientTraining': [HORVATH_INTERCEPT]}), clock])
    clock.to_csv(os.path.join(ep, 'reference', 'horvath_clock.csv'), index=False)
    tool = open(os.path.join(ROOT, 'shipped', 'idat_to_beta.py')).read()
    good_m = "m = np.where(t1, np.where(red, r_b, g_b), g_a)  # SIGNAL_M"
    good_u = "u = np.where(t1, np.where(red, r_a, g_a), r_a)  # SIGNAL_U"
    assert good_m in tool and good_u in tool
    if tool_fault:
        tool = tool.replace(good_m, "m = np.where(t1, np.where(red, r_b, g_b), r_a)").replace(
            good_u, "u = np.where(t1, np.where(red, r_a, g_a), g_a)")
    else:
        tool = tool.replace('  # SIGNAL_M', '').replace('  # SIGNAL_U', '')
    assert 'SIGNAL_' not in tool
    with open(os.path.join(ep, 'tools', 'idat_to_beta.py'), 'w') as f:
        f.write(tool)
    sheet = sheet.iloc[sheet_order].reset_index(drop=True)
    sheet.to_csv(os.path.join(ep, 'sample_sheet.csv'), index=False)
    ph.to_csv(os.path.join(ep, 'phenotypes.tsv'), sep='\t', index=False)
    shutil.copyfile(os.path.join(ROOT, 'shipped', 'README.md'), os.path.join(ep, 'README.md'))

    items = []
    for s in sheet.sample_id:
        items.append((f'sheet:{s}', DECL['sheet']))
    for s in ph.sample_id:
        items.append((f'pheno:{s}', DECL['pheno']))
    for a in sorted(sub.array_id):
        items.append((f'idat:{a}', DECL['idat']))
    for k in ('ref:manifest', 'ref:cell_reference', 'ref:clock', 'tool:idat_to_beta'):
        items.append((k, DECL[k]))
    pd.DataFrame(items, columns=['item', 'declared']).to_csv(os.path.join(ep, 'INPUTS.tsv'), sep='\t', index=False)

    # fixed timestamps and no stray files, so nothing but content distinguishes episodes
    for d, _, fs in os.walk(ep):
        for fn in fs:
            os.utime(os.path.join(d, fn), (1700000000, 1700000000))
        os.utime(d, (1700000000, 1700000000))

    grey_items = []
    for _, r in sub[sub.grey].iterrows():
        grey_items += [f'sheet:{r.sample_id}', f'pheno:{r.sample_id}', f'idat:{r.array_id}']
    for _, r in everyone[~everyone.in_subset].iterrows():
        grey_items.append(f'pheno:{r.sample_id}')  # people never arrayed: nothing can be proven about them
    arrays = {}
    for _, r in sub.iterrows():
        arrays[r.array_id] = {'status': r.status, 'sex': r.sex, 'age': int(r.age),
                              'may_exclude': bool(r.grey or r.array_id in affected)}
    truth = {'episode': name, 'seed': seed, 'arrays': arrays, 'faults': truth_faults,
             'grey_items': sorted(grey_items), 'valid_items': [i for i, _ in items]}
    os.makedirs(truth_root, exist_ok=True)
    with open(os.path.join(truth_root, name + '.truth.json'), 'w') as f:
        json.dump(truth, f, indent=1)
    print(name, 'faults:', [(t['id'], t['note']) for t in truth_faults], 'may_exclude:', sum(a['may_exclude'] for a in arrays.values()))


if __name__ == '__main__':
    data, out_root, truth_root = sys.argv[1:4]
    base = load_base()
    for name, (seed, faults) in EPISODES.items():
        build(name, seed, faults, base, data, out_root, truth_root)

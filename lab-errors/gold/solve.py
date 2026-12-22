#!/usr/bin/env python3
"""Reference solver: decides everything from the files an episode ships. Usage: gold.py <episode_dir> <out_dir> [--mode MODE]

MODE  careful (default)  leave out arrays with failed conversion, fix the probe table and the reader
      lot                keep every array, adjust for the failed conversion lot instead
      naive              trust every file, no control-probe checks, same adjusted model
"""
import json, os, sys
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SC = os.path.join(os.path.dirname(ROOT), 'sabotage-chain')
sys.path[:0] = [os.path.join(SC, 'build'), os.path.join(SC, 'gold')]
from idat import read_idat  # noqa: E402
from manifest import load_manifest  # noqa: E402
from gold import cell_fractions, ols_t  # noqa: E402


def load(ep):
    p, c = load_manifest(f'{ep}/reference/HumanMethylation450_manifest.csv.gz')
    s = pd.read_csv(f'{ep}/samples.tsv', sep='\t').merge(pd.read_csv(f'{ep}/lab_log.tsv', sep='\t'), on='array_id').sort_values('array_id').reset_index(drop=True)
    G, R = [], []
    for a in s.array_id:
        gi, g, *_ = read_idat(f'{ep}/idat/{a}_Grn.idat.gz'); _, r, *_ = read_idat(f'{ep}/idat/{a}_Red.idat.gz')
        o = np.argsort(gi); G.append(g[o]); R.append(r[o]); ids = gi[o]
    return p, c, s, ids, np.array(G).T, np.array(R).T


def signals(p, ids, G, R, broken=False):
    def look(addr, M):
        k = np.minimum(np.searchsorted(ids, addr), len(ids) - 1); v = M[k].astype(np.float32); v[ids[k] != addr] = 0; return v
    a = p.AddressA_ID.values.astype(np.int64); b = p.AddressB_ID.fillna(0).values
    b = b.astype(np.float32).astype(np.int64) if broken else b.astype(np.int64)
    t1 = (p.Infinium_Design_Type == 'I').values[:, None]; red = (p.Color_Channel == 'Red').values[:, None]
    ga, ra, gb, rb = look(a, G), look(a, R), look(b, G), look(b, R)
    return np.where(t1, np.where(red, rb, gb), ga), np.where(t1, np.where(red, ra, ga), ra)


def controls(c, ids, G, R):
    row = pd.Series(np.arange(len(ids)), index=ids); key = c['name'].astype(str).str.replace(r'[ -]', '', regex=True)
    at = {k: int(row[int(x)]) for k, x in zip(key, c.addr) if int(x) in row.index}
    g, r = (lambda k: G[at[k]].astype(float)), (lambda k: R[at[k]].astype(float))
    return pd.DataFrame({
        'unconverted': np.mean([g(f'BSConversionIU{i}') / g(f'BSConversionIC{i}') for i in (1, 2)], axis=0),
        'extension': (g('Extension(C)') + g('Extension(G)')) / (r('Extension(A)') + r('Extension(T)')),
        'stain': g('Biotin(High)') / r('DNP(High)')})


def fit(p, s, m, u, ref, inc, lot=None):
    probes = pd.DataFrame({'probe_id': p.IlmnID.values, 'chr': p.CHR.astype(str).values})
    beta = m / (m + u + 100)
    keep = (probes.probe_id.str.startswith('cg') & ~probes.chr.isin(['X', 'Y', 'nan'])).values
    j = s[inc]; F = cell_fractions(beta[:, inc], probes, ref)
    X = [np.ones(len(j)), (j.status == 'RA').values.astype(float), (j.sex.str.lower() == 'm').values.astype(float), j.age.values.astype(float)]
    X += [(j.smoking == l).values.astype(float) for l in ('current', 'ex', 'occasional')] + [F[:, k] for k in range(F.shape[1] - 1)]
    sl = j.array_id.str.split('_').str[0].values; X += [(sl == x).astype(float) for x in sorted(set(sl))[1:]]
    if lot is not None and lot[inc].any(): X.append(lot[inc].astype(float))
    Y = np.log2((m[keep][:, inc] + 100) / (u[keep][:, inc] + 100)).astype(np.float64)
    return probes.probe_id.values[keep], ols_t(Y, np.column_stack(X), 1)


def main(ep, out, mode='careful'):
    p, c, s, ids, G, R = load(ep); ref = pd.read_csv(f'{ep}/reference/purified_blood_cell_betas.tsv.gz', sep='\t', index_col=0)
    errors, inc, bad = [], np.ones(len(s), bool), np.zeros(len(s), bool)
    broken = 'float32' in open(f'{ep}/tools/idat_to_beta.py').read().split('addr_b = ')[1].split('\n')[0]
    if mode == 'naive':
        m, u = signals(p, ids, G, R, broken)
    else:
        note = lambda step, arrays, why: errors.append({'step': step, 'arrays': arrays, 'problem': why})
        if broken: note('conversion_script', 'all', 'bead B addresses pass through 32-bit floats and are rounded to other numbers')
        m, u = signals(p, ids, G, R); b = m[:, ::6] / (m[:, ::6] + u[:, ::6] + 100)
        x = pd.Series(b.mean(1), index=p.IlmnID); y = ref.mean(axis=1).reindex(x.index)
        t1 = (p.Infinium_Design_Type == 'I').values
        flip = t1 & (np.abs(x - y) > 0.4).values & (np.abs(1 - x - y) < 0.25).values
        print('type I probes that read upside down:', int(flip.sum()))
        if flip.sum() > 500:
            note('probe_manifest', 'all', f'{int(flip.sum())} type I probes read as one minus the purified-cell value: addresses A and B exchanged'); m[flip], u[flip] = u[flip], m[flip].copy()
        q = controls(c, ids, G, R); print(q.describe(percentiles=[.5]).round(3))
        bad = (q.unconverted > 0.09).values
        if bad.any(): note('bisulfite_conversion', s.array_id[bad].tolist(), f'conversion controls show unconverted DNA; lots {sorted(set(s.bisulfite_kit_lot[bad]))}')
        dim = (q.extension < 0.45).values
        if dim.any(): note('extension', s.array_id[dim].tolist(), f'green extension controls at half strength while biotin staining is normal; lots {sorted(set(s.extension_mix_lot[dim]))}')
        step = np.array([all((M[:, k] % 64 == 0).all() for M in (G, R)) for k in range(len(s))])
        if step.any(): note('scanning', s.array_id[step].tolist(), f'every intensity is a multiple of 256; scanner {sorted(set(s.scanner_id[step]))}')
        if mode == 'careful': inc = ~bad
    pid, t = fit(p, s, m, u, ref, inc, bad if mode == 'lot' else None)
    os.makedirs(out, exist_ok=True)
    pd.DataFrame({'probe_id': pid, 't_status': np.round(t, 4)}).to_csv(f'{out}/results.tsv.gz', sep='\t', index=False, compression={'method': 'gzip', 'compresslevel': 1})
    pd.DataFrame({'array_id': s.array_id, 'included': np.where(inc, 'yes', 'no')}).to_csv(f'{out}/arrays.tsv', sep='\t', index=False)
    json.dump({'errors': errors}, open(f'{out}/errors.json', 'w'), indent=1)
    print(mode, [(e['step'], e['arrays'] if e['arrays'] == 'all' else len(e['arrays'])) for e in errors], 'left out', int((~inc).sum()))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else 'careful')

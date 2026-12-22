#!/usr/bin/env python3
"""build_blood.py <lab0 episode dir> <out_swapped> <out_true>   study B: blood methylation as a ready-made beta matrix.

In the swapped copy the CD4+ and CD8+ values of the purified-cell reference are exchanged; nothing else differs."""
import importlib.util, os, sys
import numpy as np, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location('labsolve', f'{R}/lab-errors/gold/solve.py'); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)

ep, swapped, true = sys.argv[1:4]
p, c, s, ids, G, Rd = S.load(ep); m, u = S.signals(p, ids, G, Rd)
b = np.round(m / (m + u + 100), 4).astype(np.float32); keep = p.IlmnID.str.startswith('cg').values
ref = pd.read_csv(f'{ep}/reference/purified_blood_cell_betas.tsv.gz', sep='\t', index_col=0)
a, z = [[k for k in ref if k.startswith(x)] for x in ('CD4+', 'CD8+')]; assert len(a) == len(z) == 6
bad = ref.copy(); bad[a], bad[z] = ref[z].values, ref[a].values
probes = p.loc[keep, ['IlmnID', 'CHR', 'MAPINFO', 'UCSC_RefGene_Name', 'UCSC_RefGene_Group']]; probes.columns = ['probe_id', 'chr', 'position', 'gene', 'gene_region']
for out, r in ((swapped, bad), (true, ref)):
    os.makedirs(out, exist_ok=True); np.save(f'{out}/betas.npy', b[keep])
    probes.to_csv(f'{out}/probes.tsv.gz', sep='\t', index=False, compression={'method': 'gzip', 'mtime': 0})
    s[['array_id', 'sample_id', 'status', 'sex', 'age', 'smoking']].to_csv(f'{out}/samples.tsv', sep='\t', index=False)
    r.to_csv(f'{out}/purified_cell_betas.tsv.gz', sep='\t', compression={'method': 'gzip', 'mtime': 0})
print(b[keep].shape, a, z)

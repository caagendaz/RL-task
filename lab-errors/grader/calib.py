#!/usr/bin/env python3
"""calib.py <results.tsv.gz of the reference solver on lab0> <cell_reference> <../sabotage-chain common.npz> <out.npz>"""
import sys
import numpy as np, pandas as pd
t = pd.read_csv(sys.argv[1], sep='\t', index_col=0).t_status
low = pd.read_csv(sys.argv[2], sep='\t', index_col=0).mean(axis=1).reindex(t.index)
c = np.load(sys.argv[3]); sig = pd.Series(c['cell_sig'], index=c['probe_id']).reindex(t.index)
np.savez_compressed(sys.argv[4], probe=np.array([str(x) for x in t.index], dtype='U'), t=t.values.astype('f4'), ref=low.values.astype('f4'), sig=sig.values.astype('f4'))

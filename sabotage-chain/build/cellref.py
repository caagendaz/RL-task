"""Build the purified-cell reference table from the GSE35069 series matrix (betas)."""
import gzip, sys
import numpy as np, pandas as pd
src, out = sys.argv[1], sys.argv[2]
titles = None; rows = []; ids = []
with gzip.open(src, 'rt') as f:
    for line in f:
        if line.startswith('!Sample_title'):
            titles = [x.strip('"') for x in line.rstrip('\n').split('\t')[1:]]
        if line.startswith('!series_matrix_table_begin'):
            break
    header = f.readline()
    for line in f:
        if line.startswith('!'): break
        p = line.rstrip('\n').split('\t')
        ids.append(p[0].strip('"')); rows.append([float(x) if x not in ('', 'null', 'NA') else np.nan for x in p[1:]])
X = pd.DataFrame(np.array(rows, np.float32), index=ids, columns=titles)
print(X.shape, X.isna().mean().mean())
keep = [c for c in X.columns if c.split('_')[0] in ('CD4+', 'CD8+', 'CD56+', 'CD19+', 'CD14+', 'Gran')]
with gzip.GzipFile(out, 'wb', mtime=0) as g:  # fixed mtime so the file is byte-reproducible
    g.write(X[keep].round(4).to_csv(sep='\t', index_label='probe_id').encode())
print(keep)

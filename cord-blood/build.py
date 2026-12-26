#!/usr/bin/env python3
"""build.py <data_dir> <key.json>   downloads the public files from GEO and writes the data the solver sees, unaltered, and the answer key.
Set GEO_DIR to a folder that already holds the three downloads to skip them."""
import csv, gzip, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
B = 'https://ftp.ncbi.nlm.nih.gov/geo'
FILES = {'blood.gz': f'{B}/series/GSE103nnn/GSE103253/matrix/GSE103253_series_matrix.txt.gz', 'sorted.gz': f'{B}/series/GSE68nnn/GSE68456/matrix/GSE68456_series_matrix.txt.gz',
         'sites.gz': f'{B}/platforms/GPL13nnn/GPL13534/suppl/GPL13534_HumanMethylation450_15017482_v.1.1.csv.gz'}


def fetch(item):
    p = os.path.join(SRC, item[0])
    if not os.path.exists(p):
        subprocess.run(['curl', '-fsS', '--retry', '6', '--retry-all-errors', '-o', p + '.part', item[1]], check=True); os.replace(p + '.part', p)


def matrix(name):
    meta, ids, rows = {}, [], []
    with gzip.open(os.path.join(SRC, name), 'rt', errors='replace') as f:
        for line in f:
            if line.startswith('!Sample_'):
                p = line.rstrip('\n').split('\t'); meta.setdefault(p[0], []).append([x.strip('"') for x in p[1:]])
            elif line[0] == '"' and not line.startswith('"ID_REF"'):
                a, b = line.rstrip('\n').split('\t', 1); ids.append(a.strip('"')); rows.append(np.array([x if x not in ('', 'null', 'NA') else 'nan' for x in b.split('\t')], 'f4'))
    return meta, ids, np.array(rows, 'f4')


def main(out, keyfile):
    os.makedirs(out, exist_ok=True); os.makedirs(SRC, exist_ok=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(fetch, FILES.items()))
    ann, h = {}, None
    for r in csv.reader(gzip.open(os.path.join(SRC, 'sites.gz'), 'rt', errors='replace')):
        if h is None: h = [r.index(x) for x in ('CHR', 'MAPINFO', 'UCSC_RefGene_Name')] if r and r[0] == 'IlmnID' else None
        elif len(r) > max(h): ann[r[0]] = [r[i] for i in h]
    m, ids, b = matrix('blood.gz'); o = np.random.default_rng(7).permutation(b.shape[1]); b = b[:, o]   # only the order and the names of the samples change
    np.save(f'{out}/methylation.npy', b)
    with open(f'{out}/samples.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['sample', 'array', 'tissue', 'group'])
        for n, j in enumerate(o): w.writerow([f'S{n + 1:03d}', m['!Sample_title'][0][j], *m['!Sample_source_name_ch1'][0][j].split(', ')])
    with open(f'{out}/sites.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['site', 'chromosome', 'position', 'gene']); w.writerows([i, *ann[i]] for i in ids)
    m, i2, r = matrix('sorted.gz'); pos = {x: k for k, x in enumerate(i2)}; full = np.full((len(ids), r.shape[1]), np.nan, 'f4')
    k = [(a, pos[x]) for a, x in enumerate(ids) if x in pos]; full[[a for a, _ in k]] = r[[c for _, c in k]]; np.save(f'{out}/sorted_cells.npy', full)
    ch = m['!Sample_characteristics_ch1']; get = lambda j, p: next((c[j][len(p):].strip() for c in ch if c[j].startswith(p)), '')
    with open(f'{out}/sorted_cells.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['sample', 'name', 'cell_type', 'sorting'])
        for j, g in enumerate(m['!Sample_geo_accession'][0]): w.writerow([g, m['!Sample_title'][0][j], get(j, 'cell type:'), get(j, 'facs strategy:')])
    from key import make
    json.dump(make(out), open(keyfile, 'w'), separators=(',', ':')); open(keyfile, 'a').write('\n')


if __name__ == '__main__':
    SRC = os.environ.get('GEO_DIR', '/tmp/geo'); main(*sys.argv[1:])

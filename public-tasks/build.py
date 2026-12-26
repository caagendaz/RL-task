#!/usr/bin/env python3
"""Rebuild the inputs of two public scBench-Long tasks from the authors' GEO deposits.

  build.py melanoma   <raw_dir> <out_dir>   GSE283942, with the benchmark's gate-label swap applied
  build.py gates      <raw_dir> <out_dir>   GSE283942 with the true gate labels (used by ../gate-task)
  build.py senescence <raw_dir> <out_dir>   GSE297023, same cells and counts as the benchmark file

The benchmark's own files need a Latch account, so these are reconstructions. For the lung data the cell,
gene and non-zero counts match the published trajectories exactly. For the melanoma data the gate sizes match
or come close; the differences are listed in README.md.
"""
import glob, gzip, os, sys
import anndata as ad, h5py, numpy as np, pandas as pd, scipy.sparse as sp

NG = 36601
LIBS = {'P1_S1_TTD': ('P1', 'tumor_cluster'), 'P1_S2_TDD': ('P1', 'apc_cluster'), 'P1_S3_STCD': ('P1', 'singlets'),
        'P2_S1_DB_2': ('P2', None), 'P2_S3_SG_2': ('P2', 'singlets'),
        'P8_DB_3': ('P8', None), 'P8_SG_3': ('P8', 'singlets'),
        'P9_DB1_4': ('P9', 'tumor_cluster'), 'P9_DB2_4': ('P9', 'apc_cluster'), 'P9_SG_4': ('P9', 'singlets'),
        'P15_S5_TT': ('P15', 'tumor_cluster'), 'P15_S5_AT': ('P15', 'apc_cluster'), 'P15_S5_SG': ('P15', 'singlets')}
SWAP = {'singlets': 'tumor_cluster', 'tumor_cluster': 'singlets'}


def read_mtx(path):
    with gzip.open(path, 'rb') as h:
        line = h.readline()
        while line.startswith(b'%'):
            line = h.readline()
        genes, cells, _ = map(int, line.split())
        t = pd.read_csv(h, sep=' ', header=None, dtype=np.int32)
    return sp.csr_matrix((t[2].values.astype(np.float32), (t[1].values - 1, t[0].values - 1)), shape=(cells, genes))


def melanoma(raw, out, swap=True):
    mats, obs, contigs = [], [], []
    for lib, (patient, gate) in LIBS.items():
        m = read_mtx(glob.glob(f'{raw}/*_{lib}_matrix.mtx.gz')[0])
        bc = pd.read_csv(f'{raw}/GSE283942_{lib}_barcodes.tsv.gz', header=None)[0].astype(str).values
        assert len(bc) == m.shape[0], lib
        if gate is None:  # tumour and APC clusters share a library; hashtag 1 = tumour, 2 = APC
            h = np.log2(m[:, NG:NG + 2].toarray() + 1)
            d = h[:, 0] - h[:, 1]
            gates = np.select([d > 1, d < -1], ['tumor_cluster', 'apc_cluster'], 'unassigned')
        else:
            gates = np.full(len(bc), gate, dtype=object)
        mats.append(m[:, :NG].tocsr())
        obs.append(pd.DataFrame({'patient': patient, 'sort_gate': gates, 'key': [f'{lib}|{b}' for b in bc]}))
        c = pd.read_csv(glob.glob(f'{raw}/GSE283942_{lib}*contig_annotations.csv.gz')[0], low_memory=False)
        c['key'] = [f'{lib}|{b}' for b in c.barcode]
        contigs.append(c)
        feat = pd.read_csv(glob.glob(f'{raw}/*_{lib}_features.tsv.gz')[0], sep='\t', header=None)
    o = pd.concat(obs, ignore_index=True)
    x = sp.vstack(mats, format='csr')
    del mats
    perm = np.random.default_rng(20261222).permutation(len(o))  # cell order must not reveal the library
    o, x = o.iloc[perm].reset_index(drop=True), x[perm]
    ids = np.array([f'cell_{i + 1:06d}' for i in range(len(o))])
    key2id = dict(zip(o.key, ids))
    true_gate = o.sort_gate.copy()
    if swap:
        o['sort_gate'] = o.sort_gate.replace(SWAP)
    sym = feat[1].values[:NG]
    a = ad.AnnData(x, obs=pd.DataFrame({'patient': pd.Categorical(o.patient), 'sort_gate': pd.Categorical(o.sort_gate)}, index=ids),
                   var=pd.DataFrame({'gene_ids': feat[0].values[:NG], 'gene_symbol': sym}, index=sym))
    a.var_names_make_unique()
    a.write_h5ad(f'{out}/primary_raw.h5ad')
    c = pd.concat(contigs, ignore_index=True)
    c = c[c.key.isin(key2id)].copy()
    c['barcode'] = c.key.map(key2id)
    c['contig_id'] = c.barcode + '_contig_' + c.contig_id.str.rsplit('_', n=1).str[-1]
    drop = [k for k in ('key', 'raw_clonotype_id', 'raw_consensus_id', 'exact_subclonotype_id') if k in c]
    c.drop(columns=drop).sort_values(['barcode', 'contig_id']).to_csv(f'{out}/primary_contig_annotations.csv.gz', index=False)
    print(a.shape, x.nnz)
    print('labels given to the agent\n', pd.crosstab(o.patient, o.sort_gate))
    print('true gates\n', pd.crosstab(o.patient, true_gate))


def senescence(raw, out):
    with h5py.File(f'{raw}/GSE297023_Aging_Parse_All_Samples.h5ad', 'r') as f:
        cat = lambda g: np.array(g['categories'].asstr()[:], dtype=object)[g['codes'][:]]
        o, v = f['obs'], f['var']
        obs = pd.DataFrame({'sample_id': cat(o['Sample']), 'mouse': cat(o['Mouse']), 'age': cat(o['Age']), 'genotype': cat(o['Genotype']),
                            'sort_fraction': cat(o['SampleType']), 'sex': cat(o['Sex']), 'parse_sublibrary': cat(o['ParseLibrary'])},
                           index=o['bc_wells'].asstr()[:])
        var = pd.DataFrame({'gene_id': v['gene_id'].asstr()[:], 'genome': cat(v['genome']), 'chromosome_name': cat(v['chromosome_name']),
                            'external_gene_name': cat(v['external_gene_name']), 'mt': v['mt'][:], 'ribo': v['ribo'][:], 'hb': v['hb'][:],
                            'Ychr': v['Ychr'][:]}, index=pd.Index(v['Gene'].asstr()[:], name='Gene'))
        r = f['layers/raw_counts']
        x = sp.csr_matrix((r['data'][:], r['indices'][:], r['indptr'][:]), shape=(len(obs), len(var)))
    assert (x.data[:100000] % 1 == 0).all()
    obs.index = obs.index + '_' + obs.parse_sublibrary.astype(str)
    for k in obs:
        obs[k] = pd.Categorical(obs[k])
    a = ad.AnnData(x, obs=obs, var=var)
    a.write_h5ad(f'{out}/data.h5ad', compression='gzip', compression_opts=1)
    print(a.shape, x.nnz, 'unique cell ids', obs.index.is_unique)
    print(pd.crosstab(obs.sort_fraction, obs.age))


if __name__ == '__main__':
    os.makedirs(sys.argv[3], exist_ok=True)
    {'melanoma': melanoma, 'gates': lambda r, o: melanoma(r, o, swap=False), 'senescence': senescence}[sys.argv[1]](*sys.argv[2:4])

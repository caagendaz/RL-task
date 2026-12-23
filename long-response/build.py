#!/usr/bin/env python3
"""build.py <out_dir>   Fetch study SRP162654 (GEO GSE120502) from the recount3 public bucket and write it as three tables.
No value is changed: the gene table is recount3's own gene-level coverage sums, and the sample table holds the submitters' attributes verbatim."""
import gzip, hashlib, io, os, sys, time, urllib.request
import pandas as pd

B = 'https://recount-opendata.s3.amazonaws.com/recount3/release/human'
SRC = {
    'counts': (f'{B}/data_sources/sra/gene_sums/54/SRP162654/sra.gene_sums.SRP162654.G026.gz', '8ed0ecf5a0d3b6de74d695c3cca176eb80d5979ad6ebfe16d17b9f64a403e7f9'),
    'meta': (f'{B}/data_sources/sra/metadata/54/SRP162654/sra.sra.SRP162654.MD.gz', 'dc4d318c3079634162b3f43c2b8d847f77f90c3576d065bc27a9f34c9ea8014c'),
    'gtf': (f'{B}/annotations/gene_sums/human.gene_sums.G026.gtf.gz', '2d1bdff8d91e08f1291fd47850d9d61cfa6768cc3a4cb8516775a873b007d0f6'),
}
ATTR = {'donor id': 'donor', 'population': 'population', 'Sex': 'sex', 'treatment': 'treatment', 'flowcell': 'flowcell', 'admixture': 'admixture',
        'fraction assigned': 'fraction_assigned', 'proportion of cd14': 'proportion_cd14', 'proportion of cd20': 'proportion_cd20',
        'proportion of cd4': 'proportion_cd4', 'proportion of cd56': 'proportion_cd56', 'proportion of cd8': 'proportion_cd8'}


def fetch(name):
    url, sha = SRC[name]
    for attempt in range(6):
        try:
            data = urllib.request.urlopen(url, timeout=300).read()
            assert hashlib.sha256(data).hexdigest() == sha, f'{name}: checksum differs'
            return data
        except Exception as e:  # noqa: BLE001  retry network errors
            if attempt == 5: raise
            print(f'{name}: {e!r}; retrying', file=sys.stderr); time.sleep(5 * (attempt + 1))


def main(out):
    os.makedirs(out, exist_ok=True)
    md = pd.read_csv(io.BytesIO(fetch('meta')), sep='\t', compression='gzip', dtype=str)
    rows = []
    for _, r in md.iterrows():
        a = dict(kv.split(';;', 1) for kv in r['sample_attributes'].split('|'))
        rows.append({'run': r['external_id'], 'geo_sample': r['sample_name'], 'title': r['sample_title'], **{new: a[old] for old, new in ATTR.items()}})
    s = pd.DataFrame(rows); assert s.shape == (240, 15) and s['run'].is_unique and s['title'].is_unique
    c = pd.read_csv(io.BytesIO(fetch('counts')), sep='\t', compression='gzip', comment='#', index_col=0)
    assert c.shape == (63856, 240) and set(c.columns) == set(s['run'])
    c = c[s['run']]; c.columns = s['title']; c.index.name = 'gene_id'
    genes = {}
    for line in gzip.decompress(fetch('gtf')).decode().splitlines():
        f = line.split('\t')
        if len(f) > 8 and f[2] == 'gene':
            a = dict(x.strip().split(' ', 1) for x in f[8].strip().strip(';').split(';'))
            genes[a['gene_id'].strip('"')] = (a['gene_name'].strip('"'), f[0], a['gene_type'].strip('"'))
    g = pd.DataFrame([(i, *genes[i]) for i in c.index], columns=['gene_id', 'symbol', 'chromosome', 'gene_type'])
    s.to_csv(f'{out}/samples.tsv', sep='\t', index=False); g.to_csv(f'{out}/genes.tsv', sep='\t', index=False)
    c.to_csv(f'{out}/gene_coverage.tsv.gz', sep='\t')


if __name__ == '__main__':
    main(sys.argv[1])

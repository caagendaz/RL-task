import json, sys, collections as C
d = json.load(open(sys.argv[1]))
nuc = d['nuc']; mt = d['mt']
ov = [r for r in nuc if r['overlap']]
print('intervals', d['n_intervals'], 'nuclear GRCh38 rows', d['n_grch38_nuclear_rows'])
print('overlap rows', len(ov), 'distinct VariationID', len({r['vid'] for r in ov}))
print('symbol rows', d['n_symbol'], 'symbol&overlap', sum(1 for r in ov if r['sym']))
print('type', C.Counter(r['type'] for r in ov).most_common())
def b(s): return '<=50' if s<=50 else '51-1k' if s<=1000 else '1k-100k' if s<=100000 else '>100k'
print('span', C.Counter(b(r['span']) for r in ov))
small = [r for r in ov if r['span']<=50]
print('small', len(small), 'distinct', len({r['vid'] for r in small}), 'has_vcf', sum(r['has_vcf'] for r in small))
print(' small type', C.Counter(r['type'] for r in small))
print(' small class', C.Counter(r['cls'] for r in small))
print(' small genes', len({g for r in small for g in r['overlap']}), 'max per gene', C.Counter(g for r in small for g in r['overlap']).most_common(5))
print(' small high-confidence', sum(1 for r in small if 'True' in r['hc']))
print(' small sym', sum(r['sym'] for r in small), 'gene symbols', C.Counter(r['gene_symbol'] for r in small).most_common(12))
print(' small review', C.Counter(r['review'] for r in small))
usable = [r for r in small if r['has_vcf']]
lab = [r for r in usable if r['cls'] in ('pathogenic','likely_pathogenic','benign','likely_benign')]
print(' usable labelled', len(lab), C.Counter(r['cls'] for r in lab))
for r in lab: print('   ', r['vid'], r['chrom'], r['pv'], r['ref'], r['alt'], r['type'], r['cls'], r['gene_symbol'], r['overlap'], r['review'])
symonly = [r for r in nuc if r['sym']]
print('symbol rows detail', C.Counter((r['type'], bool(r['overlap']), r['has_vcf']) for r in symonly))
print('MT: parser rows', len(mt), 'distinct loci', len({tuple(r[:3]) for r in mt}))
print(' class', C.Counter(r[4] for r in mt))
g = C.Counter(r[3] for r in mt); print(' genes', len(g), sorted(g.values()))
pos = C.Counter(r[3] for r in mt if r[4] in ('pathogenic','likely_pathogenic')); print(' P/LP per gene', sorted(pos.values()), 'genes with any', len(pos), 'total', sum(pos.values()))
print(' type', C.Counter(r[5] for r in mt))

"""Episode 2 denominator: ClinVar rows usable by the trna-prs pipeline.
Usage: measure.py <variant_summary.txt.gz> <trna_annotations.csv> <trna-prs repo> <out.json>
"""
import csv, gzip, json, re, sys, bisect, collections
clin, annot, repo, out = sys.argv[1:5]
sys.path.insert(0, repo)
from src.parsers.clinvar_parser import ClinVarParser, NUCLEAR_TRNA_SYMBOL, CLINVAR_PATHOGENICITY_MAP

# real GtRNAdb hg38 intervals as committed by the repo (1-based inclusive)
iv = collections.defaultdict(list)
n_iv = 0
with open(annot, newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        iv[r['chrom']].append((int(r['start']), int(r['end']), r['name'], r['high_confidence'], r['activity']))
        n_iv += 1
for c in iv: iv[c].sort()
starts = {c: [x[0] for x in v] for c, v in iv.items()}
maxlen = max(e - s + 1 for v in iv.values() for s, e, *_ in v)

def hits(chrom, a, b):
    v = iv.get(chrom)
    if not v: return []
    # intervals are short (<= maxlen); find all with start <= b and end >= a
    i = bisect.bisect_right(starts[chrom], b)
    res = []
    j = i - 1
    while j >= 0 and v[j][0] >= a - maxlen - 5:
        if v[j][1] >= a: res.append(v[j])
        j -= 1
    return res

parser = ClinVarParser()
MISSING = {"", "na", "-", "-1"}
nuc_rows = []; mt_rows = []
n_grch38_nuc = 0; n_symbol = 0
with gzip.open(clin, 'rt', encoding='utf-8', newline='') as f:
    fields = f.readline().lstrip('#').rstrip('\r\n').split('\t')
    for row in csv.DictReader(f, fieldnames=fields, delimiter='\t', quoting=csv.QUOTE_NONE):
        if row['Assembly'] != 'GRCh38': continue
        ch = row['Chromosome']
        if ch in ('MT', 'M', 'chrM'):
            v = parser._normalize_record(row)
            if v is not None:
                mt_rows.append((v.position, v.reference_allele, v.alternate_allele,
                                v.trna_annotation.trna_gene, v.pathogenicity.value, row['Type'], row['ReviewStatus']))
            continue
        n_grch38_nuc += 1
        sym = bool(NUCLEAR_TRNA_SYMBOL.match(row['GeneSymbol'].strip()))
        n_symbol += sym
        try: a, b = int(row['Start']), int(row['Stop'])
        except ValueError: continue
        h = hits('chr' + ch, a, b)
        if not h and not sym: continue
        ref = row['ReferenceAlleleVCF'].strip(); alt = row['AlternateAlleleVCF'].strip(); pv = row['PositionVCF'].strip()
        has_vcf = not (ref.lower() in MISSING or alt.lower() in MISSING or pv.lower() in MISSING)
        sig = (row.get('ClinicalSignificance') or row.get('GermlineClassification') or '').strip()
        prim = re.split(r'[;,]', sig, maxsplit=1)[0].strip().lower()
        cls = CLINVAR_PATHOGENICITY_MAP.get(prim)
        nuc_rows.append(dict(vid=row['VariationID'], chrom=ch, start=a, stop=b, span=b - a + 1, type=row['Type'],
                             sym=sym, gene_symbol=row['GeneSymbol'], overlap=[x[2] for x in h],
                             hc=[x[3] for x in h], has_vcf=has_vcf, ref=ref, alt=alt, pv=pv,
                             sig=sig, cls=cls.value if cls else 'UNKNOWN', review=row['ReviewStatus']))
json.dump(dict(n_intervals=n_iv, n_grch38_nuclear_rows=n_grch38_nuc, n_symbol=n_symbol, nuc=nuc_rows, mt=mt_rows,
               parser_stats=parser.stats()), open(out, 'w'))
print(n_iv, n_grch38_nuc, n_symbol, len(nuc_rows), len(mt_rows), parser.stats())

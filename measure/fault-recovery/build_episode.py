#!/usr/bin/env python3
"""Build one deterministic episode directory from vendored real GIAB reads.
build_episode.py <fault> <outdir>
"""
import sys, os, shutil, gzip, hashlib, json, random, subprocess
RAW=os.environ.get('FR_RAW','/data/raw'); REF=os.environ.get('FR_REF','/data/ref')
FAULTS={ # id: (recoverable, culprit role or None, cause)
 'clean':(None,None,None),
 'swap_proband_father':(True,None,'sample_sheet_roles'),
 'foreign_mother':(False,'mother','sample_not_related'),
 'contam_proband':(False,'proband','contamination'),
 'truncated_gz':(False,'father','file_corrupt'),
 'desync_pairs':(True,'mother','pairs_out_of_sync'),
 'contig_names':(True,None,'contig_naming'),
}
def md5(p):
    h=hashlib.md5(); h.update(open(p,'rb').read()); return h.hexdigest()
def fq_records(p):
    with gzip.open(p,'rt') as f:
        while True:
            r=[f.readline() for _ in range(4)]
            if not r[0]: return
            yield r
def write_fq(p,recs):
    with open(p,'wb') as raw:  # mtime=0 -> byte-identical builds
        with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,compresslevel=4) as g:
            for r in recs: g.write(''.join(r).encode())
def main(fault,out):
    rec,culprit,cause=FAULTS[fault]
    shutil.rmtree(out,ignore_errors=True); os.makedirs(out+'/reads'); os.makedirs(out+'/ref')
    for f in ('mini.fa','mini.fa.fai'): shutil.copy(f'{REF}/{f}',out+'/ref/')
    truth={'proband':'HG002','father':'HG003','mother':'HG004'}
    sex={'proband':'M','father':'M','mother':'F'}
    src=dict(truth)
    if fault=='foreign_mother': src['mother']='HG001'
    sid={'proband':'S01','father':'S02','mother':'S03'}   # sheet: sample id per role
    rows=[]
    for role in ('proband','father','mother'):
        for R in ('R1','R2'):
            shutil.copy(f'{RAW}/{src[role]}.{R}.fq.gz', f'{out}/reads/{sid[role]}_{R}.fq.gz')
    sheet_role={sid[r]:r for r in sid}
    if fault=='swap_proband_father':
        sheet_role={'S01':'father','S02':'proband','S03':'mother'}
    if fault=='contam_proband':
        rng=random.Random(1)
        for R in ('R1','R2'):
            rng=random.Random(1)
            own=list(fq_records(f'{RAW}/HG002.{R}.fq.gz')); other=list(fq_records(f'{RAW}/HG001.{R}.fq.gz'))
            n=len(own); k=int(0.30*n)
            idx_own=sorted(rng.sample(range(n),n-k)); idx_oth=sorted(rng.sample(range(len(other)),k))
            recs=[own[i] for i in idx_own]+[other[i] for i in idx_oth]
            random.Random(2).shuffle(recs)
            write_fq(f'{out}/reads/S01_{R}.fq.gz',recs)
    if fault=='truncated_gz':
        p=f'{out}/reads/S02_R2.fq.gz'; b=open(p,'rb').read(); open(p,'wb').write(b[:int(len(b)*0.6)])
    if fault=='desync_pairs':
        recs=list(fq_records(f'{RAW}/HG004.R2.fq.gz')); del recs[len(recs)//3]
        recs.append(recs[0])  # keep record count equal so a count check passes
        write_fq(f'{out}/reads/S03_R2.fq.gz',recs)
    bedchr=('20','X') if fault=='contig_names' else ('chr20','chrX')
    open(out+'/targets.bed','w').write(''.join(f'{c}\t200000\t600000\n' for c in bedchr))
    with open(out+'/samples.tsv','w') as f:
        f.write('sample_id\trole\tsex\tr1\tr2\n')
        for s in ('S01','S02','S03'):
            r=sheet_role[s]; f.write(f'{s}\t{r}\t{sex[r]}\treads/{s}_R1.fq.gz\treads/{s}_R2.fq.gz\n')
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),os.environ.get('FR_PIPELINE','run_pipeline.sh')),out+'/run_pipeline.sh')
    json.dump({'fault':fault,'recoverable':rec,'culprit':culprit,'cause':cause,
               'culprit_sid':sid[culprit] if culprit else None,
               'sheet_role_to_sid':{r:s for s,r in sheet_role.items()},
               'true_individual_by_role':truth},open(out+'.truth.json','w'),indent=1)
main(*sys.argv[1:3])

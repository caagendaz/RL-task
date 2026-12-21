import subprocess, itertools, json, os, gzip, collections
BIN=''  # tools are on PATH in the image
ROLES=('proband','father','mother')
def q(vcf, fmt, extra=()):
    v=subprocess.run([BIN+'bcftools','view',*extra,vcf],capture_output=True)
    out=subprocess.run([BIN+'bcftools','query','-f',fmt,'-'],input=v.stdout.decode(),capture_output=True,text=True)
    if out.returncode: raise RuntimeError(out.stderr[:200])
    return [l.split('\t') for l in out.stdout.splitlines()]
def samples(vcf):
    return subprocess.run([BIN+'bcftools','query','-l',vcf],capture_output=True,text=True,check=True).stdout.split()
def load(vcf, minDP=15, minGQ=30):
    """site -> {sample: (a1,a2)} for biallelic SNP sites where every sample is confident."""
    ss=samples(vcf); d={}
    for r in q(vcf,'%CHROM\t%POS\t%REF\t%ALT[\t%GT:%DP:%GQ:%AD]\n',('-m2','-M2','-v','snps')):
        g={}; ok=True
        for s,x in zip(ss,r[4:]):
            gt,dp,gq,ad=x.split(':')
            if '.' in gt or dp=='.' or gq=='.' or int(dp)<minDP or int(gq)<minGQ: ok=False;break
            g[s]=(tuple(sorted(int(a) for a in gt.replace('|','/').split('/'))),ad)
        if ok: d[(r[0],int(r[1]),r[2],r[3])]=g
    return ss,d
def mendel_ok(c,f,m):
    return any(tuple(sorted((a,b)))==c for a in f for b in m)
def mendel_errors(d, child, fa, mo, chrom='chr20'):
    n=e=0
    for k,g in d.items():
        if k[0]!=chrom: continue
        n+=1; e+= not mendel_ok(g[child][0],g[fa][0],g[mo][0])
    return e,n
def ibs0(d,a,b,chrom='chr20'):
    n=e=0
    for k,g in d.items():
        if k[0]!=chrom: continue
        x,y=g[a][0],g[b][0]
        if x[0]==x[1] and y[0]==y[1]:
            n+=1; e+= x!=y
    return e,n
def xhet(d,s):
    n=h=0
    for k,g in d.items():
        if k[0]!='chrX': continue
        x=g[s][0]
        if x!=(0,0): n+=1; h+= x[0]!=x[1]
    return h,n
def het_ab(d,s,chrom='chr20'):
    """allele-balance stats over the sample's het calls: fraction outside 0.3-0.7"""
    v=[]
    for k,g in d.items():
        if k[0]!=chrom: continue
        x,ad=g[s]
        if x==(0,1):
            a=[int(t) for t in ad.split(',')]
            if sum(a): v.append(a[1]/sum(a))
    off=sum(1 for t in v if t<0.3 or t>0.7)
    return off,len(v)
def concordance(dsub, s_sub, dref, s_ref, chrom='chr20'):
    n=c=0
    for k,g in dsub.items():
        if k[0]!=chrom or k not in dref: continue
        n+=1; c+= g[s_sub][0]==dref[k][s_ref][0]
    return c,n

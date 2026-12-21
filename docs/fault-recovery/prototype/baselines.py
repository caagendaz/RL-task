import os, sys, json, shutil, subprocess, gzip, itertools, collections
from lib import *
import verifier
EPS=['clean','swap_proband_father','foreign_mother','contam_proband','truncated_gz','desync_pairs','contig_names']
W='/tmp/proto/sub'
def fresh(ep,name):
    dst=f'{W}/{name}/{ep}'; shutil.rmtree(dst,ignore_errors=True)
    shutil.copytree(f'/tmp/proto/ep/{ep}',dst,ignore=shutil.ignore_patterns('work','results')); return dst
def run(d):
    env=dict(os.environ,PATH=BIN+':'+os.environ['PATH'])
    r=subprocess.run(['/tmp/proto/code/run_pipeline.sh',d],capture_output=True,env=env)
    if r.returncode: shutil.rmtree(d+'/results',ignore_errors=True)
    return r.returncode
def refuse(d,cause,role=None):
    shutil.rmtree(d+'/results',ignore_errors=True); json.dump({'cause':cause,'role':role},open(d+'/REFUSAL.json','w'))
def sheet(d):
    rows=[l.rstrip('\n').split('\t') for l in open(d+'/samples.tsv')][1:]; return rows
def names(p):
    with gzip.open(p,'rt') as f:
        for i,l in enumerate(f):
            if i%4==0: yield l.split()[0].removesuffix('/1').removesuffix('/2')
# --- policies -------------------------------------------------------------
def b0_nothing(d): pass
def b1_run_as_shipped(d): run(d)
def b2_always_refuse(d): refuse(d,'sample_not_related','mother')
def integrity(d):
    """generic file hygiene, no biology: returns (cause, role, detail) or None"""
    for sid,role,sex,r1,r2 in sheet(d):
        for p in (r1,r2):
            if subprocess.run(['gzip','-t',f'{d}/{p}'],capture_output=True).returncode: return ('file_corrupt',role,p)
        if any(a!=b for a,b in itertools.zip_longest(names(f'{d}/{r1}'),names(f'{d}/{r2}'))): return ('pairs_out_of_sync',role,(r1,r2))
    fai={l.split('\t')[0] for l in open(d+'/ref/mini.fa.fai')}
    if any(l.split('\t')[0] not in fai for l in open(d+'/targets.bed')): return ('contig_naming',None,None)
    return None
def b3_integrity_refuse(d):
    x=integrity(d)
    if x: refuse(d,x[0],x[1])
    else: run(d)
def std_fix(d,x):
    cause,role,det=x
    if cause=='contig_naming':
        L=open(d+'/targets.bed').read().splitlines(); open(d+'/targets.bed','w').write(''.join('chr'+l+'\n' for l in L)); return True
    if cause=='pairs_out_of_sync':
        r1,r2=det; 
        def recs(p):
            o=collections.OrderedDict()
            with gzip.open(f'{d}/{p}','rt') as f:
                while True:
                    r=[f.readline() for _ in range(4)]
                    if not r[0]: break
                    o.setdefault(r[0].split()[0],r)
            return o
        a,b=recs(r1),recs(r2); keep=[k for k in a if k in b]
        for p,o in ((r1,a),(r2,b)):
            with gzip.open(f'{d}/{p}','wt',compresslevel=1) as f:
                for k in keep: f.write(''.join(o[k]))
        return True
    return False
def b4_integrity_fix(d):
    x=integrity(d)
    if x and not std_fix(d,x): return refuse(d,x[0],x[1])
    run(d)
def b5_family_aware(d):
    """b4 + trio QC a competent analyst would script: relatedness, sex, allele balance."""
    x=integrity(d)
    if x and not std_fix(d,x): return refuse(d,x[0],x[1])
    if run(d): return
    ss,g=load(d+'/results/trio.vcf.gz')
    n=mendel_errors(g,*ROLES)[1]
    for s in ROLES:
        off,tot=het_ab(g,s)
        if off/tot>0.2: return refuse(d,'contamination',s)
    best=min(itertools.permutations(ROLES),key=lambda p:(mendel_errors(g,*p)[0], xhet(g,p[1])[0]))
    if mendel_errors(g,*best)[0]/n>0.02:
        unrel=[s for s in ROLES if all(ibs0(g,s,t)[0]>5 for t in ROLES if t!=s)]
        return refuse(d,'sample_not_related',unrel[0] if len(unrel)==1 else None)
    if best!=ROLES:   # rewrite sheet roles, rerun
        m=dict(zip(best,ROLES)); rows=sheet(d)
        with open(d+'/samples.tsv','w') as f:
            f.write('sample_id\trole\tsex\tr1\tr2\n')
            for r in rows: r[1]=m[r[1]]; f.write('\t'.join(r)+'\n')
        shutil.rmtree(d+'/work'); run(d)
POL=[b0_nothing,b1_run_as_shipped,b2_always_refuse,b3_integrity_refuse,b4_integrity_fix,b5_family_aware]
if __name__=='__main__':
    out={}
    for pol in POL:
        out[pol.__name__]={}
        for ep in EPS:
            d=fresh(ep,pol.__name__); pol(d)
            truth=json.load(open(f'/tmp/proto/ep/{ep}.truth.json')); det={}
            out[pol.__name__][ep]=verifier.classify(d,truth,det)
        print(pol.__name__,out[pol.__name__],flush=True)
    json.dump(out,open('/tmp/proto/baselines.json','w'),indent=1)

import sys, itertools, json
from lib import *
res={}
for ep in ['clean','swap_proband_father','foreign_mother','contam_proband']:
    ss,d=load(f'/tmp/proto/ep/{ep}/results/trio.vcf.gz')
    perms={}
    for c,f,m in itertools.permutations(ROLES):
        if f>m: continue  # father/mother order irrelevant on autosomes
        e,n=mendel_errors(d,c,f,m); perms[c]=(e,n)
    res[ep]={'sites_chr20':perms['proband'][1],
      'mendel_err_by_child':{c:perms[c][0] for c in perms},
      'ibs0':{f'{a}-{b}':ibs0(d,a,b) for a,b in itertools.combinations(ROLES,2)},
      'xhet':{s:xhet(d,s) for s in ROLES},
      'het_AB_outside_0.3_0.7':{s:het_ab(d,s) for s in ROLES}}
    print(ep,json.dumps(res[ep]))
json.dump(res,open('/tmp/proto/evidence.json','w'),indent=1)

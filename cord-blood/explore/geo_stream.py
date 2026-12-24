import sys,gzip,numpy as np,json
out,pat=sys.argv[1],sys.argv[2].lower()
meta={};keep=None;ids=[];rows=[]
f=gzip.open(sys.stdin.buffer,'rt',errors='replace')
for l in f:
    if l.startswith('!Sample_'):
        p=l.rstrip('\n').split('\t');meta.setdefault(p[0],[]).append([x.strip('"') for x in p[1:]])
    elif l.startswith('"ID_REF"') or l.startswith('ID_REF'):
        n=len(meta['!Sample_geo_accession'][0])
        txt=[' | '.join(v[i] for k in ('!Sample_title','!Sample_source_name_ch1','!Sample_characteristics_ch1') for v in meta.get(k,[]) if i<len(v)) for i in range(n)]
        keep=[i for i in range(n) if pat in txt[i].lower()]
        json.dump({'gsm':[meta['!Sample_geo_accession'][0][i] for i in keep],'txt':[txt[i] for i in keep],'all':txt},open(out+'.json','w'))
        print(n,len(keep),flush=True)
    elif keep is not None and l[0]!='!':
        p=l.rstrip('\n').split('\t')
        if len(p)<2: continue
        ids.append(p[0].strip('"'));r=[]
        for i in keep:
            try:r.append(float(p[i+1]))
            except ValueError:r.append(np.nan)
        rows.append(np.array(r,'f4'))
np.savez(out+'.npz',ids=np.array(ids),b=np.array(rows));print(len(ids))

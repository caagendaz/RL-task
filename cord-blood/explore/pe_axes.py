import json,numpy as np,collections
from scipy import stats
D='/home/user/pe/';m=json.load(open(D+'pe.json'));z=np.load(D+'pe.npz');B=z['b'];ids=z['ids']
T=np.array([t.split(' | ')[1].split(', ') for t in m['txt']]);chip=np.array([t.split('_')[0] for t in m['txt']])
print('chips',len(set(chip)))
S=B[::12];S=np.log2(np.clip(S,.001,.999)/(1-np.clip(S,.001,.999)))
# genotype-like probes: trimodal across all samples -> sample identity between tissues
rng=B.max(1)-B.min(1);tri=((B<.2)|((B>.35)&(B<.65))|(B>.8)).mean(1)
cnt=np.stack([(B<.2).mean(1),((B>.35)&(B<.65)).mean(1),(B>.8).mean(1)],1)
sn=np.where((tri>.97)&(cnt.min(1)>.08))[0];print('snp-like',len(sn))
G=B[sn].T;C=np.corrcoef(G);np.fill_diagonal(C,0)
hi=C>.85;print('matches per sample',collections.Counter(hi.sum(1).tolist()))
print('groups agree',collections.Counter((T[i,0]+'~'+T[j,0],T[i,1]==T[j,1]) for i in range(len(T)) for j in range(i) if hi[i,j]))
for i in range(len(T)):
    for j in range(i):
        if hi[i,j] and T[i,1]!=T[j,1]: print('  differ',m['gsm'][i],T[i].tolist(),m['gsm'][j],T[j].tolist(),round(C[i,j],2))
for t in ['UC-WBC','Placenta','HUVEC']:
    k=T[:,0]==t;g=T[k,1];tab=collections.defaultdict(collections.Counter)
    for c,x in zip(chip[k],g): tab[c][x[:12]]+=1
    sv=S[:,k]-S[:,k].mean(1,keepdims=True);u,s,v=np.linalg.svd(sv,full_matrices=False)
    print(t,'chips',len(tab),'PC var',(s[:4]**2/(s**2).sum()).round(3),'PC~group p',[float('%.1g'%stats.kruskal(*[v[i][g==x] for x in np.unique(g)]).pvalue) for i in range(4)])
    P=stats.zscore(v[:3],axis=1);o=np.where((abs(P)>4).any(0))[0];print('  outliers',[(np.array(m['gsm'])[k][i],g[i]) for i in o])
    M=np.log2(np.clip(B[:,k],.001,.999)/(1-np.clip(B[:,k],.001,.999)))
    def run(a,b):
        t_,p=stats.ttest_ind(M[:,a],M[:,b],axis=1);q=np.sort(p)*len(p)/np.arange(1,len(p)+1);n=np.where(q<.05)[0];return int(n[-1]+1 if len(n) else 0)
    G_={x:g==x for x in np.unique(g)};e=G_['Early-onset preeclampsia'];l=G_['Late-onset preeclampsia'];c=G_['Uncomplicated control'];pt=G_['Normotensive preterm birth']
    if t!='UC-WBC': print('  EOPEvPTB',run(e,pt),'EOPEvC',run(e,c),'LOPEvC',run(l,c))

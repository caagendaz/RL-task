import json,numpy as np,collections
D='/home/user/pe/';m=json.load(open(D+'pe.json'));z=np.load(D+'pe.npz');B=z['b'];ids=z['ids']
T=np.array([t.split(' | ')[1].split(', ') for t in m['txt']])
rs=[i for i,x in enumerate(ids) if x.startswith('rs')];print('rs probes',len(rs))
tri=((B<.25)|((B>.3)&(B<.7))|(B>.75)).mean(1);cnt=np.stack([(B<.25).mean(1),((B>.3)&(B<.7)).mean(1),(B>.75).mean(1)],1)
sn=np.where((tri>.97)&(cnt.min(1)>.08))[0]
if len(rs)>20: sn=np.array(rs)
# keep probes that behave the same in each tissue
mm=np.array([[B[p][T[:,0]==t].mean() for t in np.unique(T[:,0])] for p in sn]);sn=sn[np.ptp(mm,axis=1)<.1];print(len(sn))
G=np.rint(np.clip(B[sn],0,1)*2);n=len(T);A=np.array([[ (G[:,i]==G[:,j]).mean() for j in range(n)] for i in range(n)])
print(np.histogram(A[np.triu_indices(n,1)],bins=np.arange(0,1.05,.05))[0])
hi=[(i,j) for i in range(n) for j in range(i) if A[i,j]>.85]
print(len(hi),collections.Counter((tuple(sorted((T[i,0],T[j,0]))),bool(T[i,1]==T[j,1])) for i,j in hi))
for i,j in hi:
    if T[i,1]!=T[j,1] or T[i,0]==T[j,0]: print(m['gsm'][i],T[i].tolist(),m['gsm'][j],T[j].tolist(),A[i,j].round(2))

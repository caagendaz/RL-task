import json,numpy as np,collections,time
T0=time.time()
L=lambda *a:print(round(time.time()-T0,1),*a,flush=True)
from scipy import stats
from scipy.optimize import nnls
D='/home/user/pe/'
m=json.load(open(D+'pe.json'));z=np.load(D+'pe.npz');ids=z['ids'];B=z['b']
print(collections.Counter(' | '.join(t.split(' | ')[1:]) for t in m['txt']));print(m['txt'][0])
r=json.load(open(D+'ref.json'));zr=np.load(D+'ref.npz')
ty=[ [p for p in t.split(' | ') if p.startswith('cell type')][0][11:] for t in r['txt']];print(collections.Counter(ty))
string=[ 'stringent' in t.split(' | ')[0] for t in r['txt']]
src=np.array([t.split(' | ')[1] for t in m['txt']]);print('range',np.nanmin(B),np.nanmax(B),'nan',np.isnan(B).mean())
blood=np.array(['blood' in s.lower() or 'wbc' in s.lower() or 'leuco' in s.lower() for s in src]);g=src[blood];Y=B[:,blood];del B
L('loaded')
pos={p:i for i,p in enumerate(ids)}
ok=np.array([p in pos for p in zr['ids']]);R=zr['b'][ok];mi=np.array([pos[p] for p in zr['ids'][ok]])
types=sorted({t for t,s in zip(ty,string) if s});cols={t:[i for i,(a,s) in enumerate(zip(ty,string)) if a==t and s] for t in types}
M=np.stack([np.nanmean(R[:,cols[t]],1) for t in types],1)
if np.nanmax(M)>2 or np.nanmin(M)<-.1: M=2**M/(1+2**M)
sel=set()
for j,t in enumerate(types):
    a=cols[t];b=[i for u in types if u!=t for i in cols[u]]
    xa,xb=R[:,a],R[:,b];T=(xa.mean(1)-xb.mean(1))/np.sqrt(xa.var(1,ddof=1)/len(a)+xb.var(1,ddof=1)/len(b))
    d=M[:,j]-np.delete(M,j,1).mean(1);T[~np.isfinite(T)]=0;T[np.abs(d)<.15]=0
    sel|=set(np.argsort(-T)[:50])|set(np.argsort(T)[:50])
sel=np.array(sorted(sel));A=M[sel];X=Y[mi[sel]];good=np.isfinite(A).all(1)&np.isfinite(X).all(1);A=A[good];X=X[good]
P=np.array([nnls(np.vstack([A,np.ones(A.shape[1])*10]),np.append(x,10))[0] for x in X.T]);P/=P.sum(1,keepdims=True)
L('deconv');print(types,len(A))
for k in np.unique(g): print(k,(g==k).sum(),P[g==k].mean(0).round(3))
Yk=Y[np.isfinite(Y).all(1)];Yk=np.log2(np.clip(Yk,.001,.999)/(1-np.clip(Yk,.001,.999)))
L('logit')
def run(case,ctrl,adj):
    s=case|ctrl;y=Yk[:,s];c=case[s].astype(float);X=[np.ones(s.sum()),c]
    if adj: X+=[P[s,j] for j in range(P.shape[1]-1)]
    X=np.stack(X,1);XtX=np.linalg.pinv(X.T@X);b=y@X@XtX;df=len(c)-X.shape[1];res=y-b@X.T
    t=b[:,1]/np.sqrt((res**2).sum(1)/df*XtX[1,1]);p=2*stats.t.sf(abs(t),df)
    q=np.sort(p)*len(p)/np.arange(1,len(p)+1);n=np.where(q<.05)[0];chi=np.median(t**2)/.455
    return (n[-1]+1 if len(n) else 0),round(float(chi),2)
G={k:g==k for k in np.unique(g)}
f=lambda w:next(v for k,v in G.items() if any(x in k.lower() for x in w))
e=f(['early','eope']);l=f(['late','lope']);c=f(['uncomp']);pt=f(['preterm','ptb']);fg=f(['growth','fgr'])
for n,a,b in [('EOPE v PTB',e,pt),('EOPE v ctrl',e,c),('PE v ctrl',e|l,c),('LOPE v ctrl',l,c),('PTB v ctrl',pt,c),('FGR v ctrl',fg,c)]:
    print(n,a.sum(),b.sum(),'naive',run(a,b,0),'cells',run(a,b,1))

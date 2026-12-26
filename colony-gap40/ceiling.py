# ceiling: give the linker the true local motion (smoothed over neighbours), and see how many links it gets right; also energy of true vs found solutions
import sys,numpy as np,tifffile;import rod
from rod import *
def run(s):
    gap=40;ts=list(range(480,681,gap));par={int(r[0]):(int(r[1]),int(r[3])) for r in (l.split() for l in open(f'{L}/{s}_GT/TRA/man_track.txt'))}
    def up(c,t):
        while par[c][0]>t and par[c][1]:c=par[c][1]
        return c
    fr=[rods(tifffile.imread(f'{L}/{s}_GT/TRA/man_track{t:04d}.tif').astype(int)) for t in ts];o=[];res=[]
    for i in range(5):
        A,B=fr[i],fr[i+1];tr=np.array([up(c,ts[i]) for c in B[0]]);ix={c:k for k,c in enumerate(A[0])};t=np.array([ix.get(c,-1) for c in tr]);n=len(A[0])
        w=np.bincount(t[t>=0],B[4][t>=0],n);q=np.stack([np.bincount(t[t>=0],(B[1][:,k]*B[4])[t>=0],n) for k in(0,1)],1)/np.maximum(w,1)[:,None];ok=w>0
        D=(q-A[1])[ok];P=A[1][ok]
        # leave-one-out local linear prediction from true neighbours
        d,nb=cKDTree(P).query(P,k=min(16,len(P)));e=[]
        for a in range(len(P)):
            k=nb[a][1:];X=np.c_[np.ones(len(k)),P[k]-P[a]];e.append(np.linalg.norm(np.linalg.lstsq(X,D[k],rcond=None)[0][0]-D[a]))
        res.append(round(float(np.median(e)),1))
        p,_=link(A,B,gap,iters=1,prev=(P,D)) ;p2,_=link(A,B,gap,iters=5,prev=(P,D));o.append((round((p==t).mean(),3),round((p2==t).mean(),3)))
    return s,o,res
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(run,('00','01','03','04','02')):print(r,flush=True)

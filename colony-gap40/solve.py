#!/usr/bin/env python3
"""solve.py <data_dir> <out.json> [--no-motion]   reference method; reads only the shipped outlines.

Every cell is a rod. Over 40 minutes a rod grows by the known rate and moves with its neighbours. For each pair of pictures, the program lists the ways each cell could
continue (one cell, or two halves), and picks the set that covers the later picture best with every cell used once. The local motion is then refitted and the choice
repeated. The motion found in one pair is the first guess for the next. --no-motion takes the nearest cell after rescaling instead."""
import csv, glob, json, os, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy import sparse as sp
from concurrent.futures import ProcessPoolExecutor
def rods(m):
    ids=np.unique(m)[1:];y,x=np.nonzero(m);l=np.searchsorted(ids,m[y,x]);n=len(ids);a=np.bincount(l,minlength=n).astype(float)
    cx,cy=np.bincount(l,x,n)/a,np.bincount(l,y,n)/a;dx,dy=x-cx[l],y-cy[l];xx,yy,xy=(np.bincount(l,v,n)/a for v in (dx*dx,dy*dy,dx*dy))
    th=.5*np.arctan2(2*xy,xx-yy);lam=(xx+yy)/2+np.sqrt(((xx-yy)/2)**2+xy**2);return ids,np.c_[cx,cy],np.c_[np.cos(th),np.sin(th)],np.sqrt(12*lam),a
def link(A,B,gap,iters=10,prev=None):
    _,p,u,l0,a0=A;_,q,v,l1,a1=B;g=2**(gap/65);n,m=len(p),len(q)
    c=p.mean(0);cq=q.mean(0);s=np.sqrt(a1.sum()/a0.sum());pred=(p-c)*s+cq;lg=l0*g;t0=cKDTree(p);nb=t0.query(p,k=min(15,n))[1]
    jac=np.tile(np.eye(2)*s,(n,1,1))
    if prev is not None:
        P0,D0=prev;tk=cKDTree(P0);dd,ii=tk.query(p,k=min(40,len(P0)))
        for i in range(n):
            X=np.c_[np.ones(ii.shape[1]),P0[ii[i]]-p[i]];Y=D0[ii[i]];W=np.ones(len(X))
            for _ in range(4):
                R=np.linalg.lstsq(X*W[:,None]**.5,Y*W[:,None]**.5,rcond=None)[0];W=1/(1+(np.linalg.norm(Y-X@R,axis=1)/6)**2)
            pred[i]=p[i]+R[0];jac[i]=np.eye(2)+R[1:].T
    for it in range(iters):
        T=cKDTree(q);sig=max(6.,20-3*it);rad=2.6*sig+10
        H=[];C=[]
        w=np.einsum('nij,nj->ni',jac,u);w/=np.linalg.norm(w,axis=1,keepdims=True)
        def cost(i,pos,ln,j):
            d=q[j]-pos;return (d@d)/sig**2+ 6*(1-(w[i]@v[j])**2)+ 8*np.log(l1[j]/ln)**2
        for i in range(n):
            for j in T.query_ball_point(pred[i],rad): 
                k=cost(i,pred[i],lg[i],j)
                if k<14:H.append((i,j,-1));C.append(k)
            h=w[i]*lg[i]/4
            E=[[(cost(i,pred[i]+z*h,lg[i]/2,j),j) for j in T.query_ball_point(pred[i]+z*h,rad)] for z in (1,-1)]
            E=[sorted(e)[:7] for e in E]
            for c1,j in E[0]:
                for c2,k in E[1]:
                    if j!=k and c1+c2<20:H.append((i,j,k));C.append(.6*(c1+c2)+.5+4*np.log((a1[j]+a1[k])/(a0[i]*g))**2)
        H=np.array(H);C=np.array(C);N=len(H);r=np.r_[H[:,0],n+H[:,1],n+H[H[:,2]>=0,2]];cc=np.r_[np.arange(N),np.arange(N),np.where(H[:,2]>=0)[0]]
        M=sp.coo_matrix((np.ones(len(r)),(r,cc)),(n+m,N)).tocsr()
        # maximise coverage: reward per child and per parent covered
        cst=C-12*(1+(H[:,2]>=0))-6
        res=milp(cst,constraints=LinearConstraint(M,-np.inf,1),bounds=Bounds(0,1),integrality=np.ones(N) if it==iters-1 else np.zeros(N),options={'time_limit':10})
        S=H[(res.x>.5)];par=np.full(m,-1);par[S[:,1]]=S[:,0];z=S[:,2]>=0;par[S[z,2]]=S[z,0]
        obs=np.full((n,2),np.nan);one=S[~z];obs[one[:,0]]=q[one[:,1]];two=S[z];w1,w2=a1[two[:,1],None],a1[two[:,2],None];obs[two[:,0]]=(q[two[:,1]]*w1+q[two[:,2]]*w2)/(w1+w2)
        if it<iters-1:
            ok=np.isfinite(obs[:,0]);K=max(10,30-3*it);tk=cKDTree(p[ok]);dd,ii=tk.query(p,k=min(K,ok.sum()));po,oo=p[ok],obs[ok]
            for i in range(n):
                X=np.c_[np.ones(ii.shape[1]),po[ii[i]]-p[i]];Y=oo[ii[i]];W=np.exp(-(dd[i]/(dd[i].max()*.7+1e-9))**2)
                for _ in range(4):
                    R=np.linalg.lstsq(X*W[:,None]**.5,Y*W[:,None]**.5,rcond=None)[0];e=np.linalg.norm(Y-X@R,axis=1);W=np.exp(-(dd[i]/(dd[i].max()*.7+1e-9))**2)/(1+(e/4)**2)
                pred[i]=R[0];jac[i]=R[1:].T
    lost=par<0
    if lost.any():par[lost]=cKDTree(pred).query(q[lost])[1]
    return par,(p,pred-p)


def film(d):
    n = [rods(np.array(Image.open(p)).astype(int)) for p in sorted(glob.glob(f'{d}/cells_*.png'))]; fam, prev = n[0][0], None
    for a, b in zip(n[:-1], n[1:]):
        if '--no-motion' in sys.argv: s = np.sqrt(b[4].sum() / a[4].sum()); par = cKDTree((a[1] - a[1].mean(0)) * s + b[1].mean(0)).query(b[1])[1]
        else: par, prev = link(a, b, 40, prev=prev)
        fam = fam[par]
    own = dict(zip(n[-1][0].tolist(), fam.tolist())); return {r['cell']: own[int(r['cell'])] for r in csv.DictReader(open(f'{d}/end_cells.csv'))}


if __name__ == '__main__':
    F = sorted(glob.glob(f'{sys.argv[1]}/film_*'))
    with ProcessPoolExecutor(4) as ex: json.dump(dict(zip(map(os.path.basename, F), ex.map(film, F))), open(sys.argv[2], 'w'), indent=0)

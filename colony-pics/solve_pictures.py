#!/usr/bin/env python3
"""solve_pictures.py <data_dir> <out.json>   reference method that reads only the shipped pictures and cell points.

1. Outlines: the picture is cut at 28 brightness levels. Dark regions that are solid, no wider and no longer than a cell get a high mark, and the best set of regions that do not
   overlap is kept. In the first and last picture the shipped points split or add cells.
2. Links: the optimiser of solve.py, with no reward for following cells that are about to leave the picture.
3. The whole tracing is done with five settings, and each end cell takes the ancestor that most of them give.
The settings were chosen on the colony in archive folder 02, which is not part of the task."""
import csv, glob, json, os, sys, warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd, sparse as sp
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.spatial import cKDTree
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.measure import label, regionprops
from skimage.segmentation import watershed
warnings.filterwarnings('ignore')
QH, SEG = .6, dict(sg=.5, al=.7, ex=1.2, q0=.7, lmax=75)
SETTINGS = [(26,6,0,6,8,30,30), (26,6,0,6,6,14,10), (32,6,0,6,8,18,14), (20,6,0,6,6,14,10), (26,8,0,6,8,30,20)]


def seg(a,sg=1.0,al=3.,sig=1.5,wmax=7.5,q0=.80,lev=28,lmax=62,grow=4,ex=.5):
    a=a.astype(float);b=nd.gaussian_filter(a,sg);H=hessian_matrix(a,sigma=sig,order='rc',use_gaussian_derivatives=False);e=hessian_matrix_eigvals(H)[0]*sig**2
    f=b+al*np.maximum(e,0);fg=np.median(b[b<np.percentile(b,60)]);c0=np.percentile(b,1);T=c0+np.geomspace(2.,max(np.percentile(b,97)-c0,40)*QH,lev)
    nodes=[];prev=None;pid=None   # from the lowest threshold up
    for t in T:
        k=label(f<t,connectivity=1);ids={}
        for r in regionprops(k):
            if r.area<30:continue
            ch=[]
            if prev is not None:
                y,x=r.coords[:,0],r.coords[:,1];c=np.unique(prev[y,x]);ch=[pid[i] for i in c if i in pid]
            if r.area>3500:q=0
            else:
                w=nd.distance_transform_edt(np.pad(r.image,1)).max();s=r.solidity
                # rod quality: solid, not wider than a cell, not longer than a cell before it divides
                q=max(0,(s-q0)/(1-q0))*np.clip((wmax+1.5-w)/1.5,0,1)*np.clip((lmax+15-r.axis_major_length)/15,0,1)*np.clip((r.area-30)/60,0,1)
            nodes.append((q*r.area**ex,ch,r.coords,r.area));ids[r.label]=len(nodes)-1
        prev=k;pid=ids
    best=[0]*len(nodes);take=[False]*len(nodes)
    for i,(q,ch,_,_) in enumerate(nodes):
        s=sum(best[c] for c in ch);take[i]=q>=s and q>0;best[i]=max(q,s)
    par=set(c for n in nodes for c in n[1]);S=np.zeros(a.shape,int);st=[i for i in range(len(nodes)) if i not in par];n=0
    while st:
        i=st.pop()
        if take[i]:n+=1;c=nodes[i][2];S[c[:,0],c[:,1]]=n
        else:st+=nodes[i][1]
    m=nd.binary_dilation(S>0,iterations=grow)&(f<T[-1]*1.15);S=watershed(f,S,mask=m);c=np.bincount(S.ravel());S[c[S]<90]=0;return S


def rods(m):
    ids=np.unique(m)[1:];y,x=np.nonzero(m);l=np.searchsorted(ids,m[y,x]);n=len(ids);a=np.bincount(l,minlength=n).astype(float)
    cx,cy=np.bincount(l,x,n)/a,np.bincount(l,y,n)/a;dx,dy=x-cx[l],y-cy[l];xx,yy,xy=(np.bincount(l,v,n)/a for v in (dx*dx,dy*dy,dx*dy))
    th=.5*np.arctan2(2*xy,xx-yy);lam=(xx+yy)/2+np.sqrt(((xx-yy)/2)**2+xy**2);return ids,np.c_[cx,cy],np.c_[np.cos(th),np.sin(th)],np.sqrt(12*lam),a
def link(A, B, gap, LP, iters=10, prev=None):
    SG0,SG1,GR,EDGE_,WO,WL,WA=LP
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
        T=cKDTree(q);
        sig=max(SG1,SG0-3*it) if not GR else max(SG1,SG0*.6-1.0*it);rad=2.6*sig+10
        cen=p.mean(0) if prev is None else p[np.argmin(np.linalg.norm(pred-p,axis=1))];dist=np.linalg.norm(p-cen,axis=1);act=dist<=np.quantile(dist,min(1,.25+.75*(it+1)/(iters-3))) if GR else np.ones(n,bool)
        H=[];C=[]
        w=np.einsum('nij,nj->ni',jac,u);w/=np.linalg.norm(w,axis=1,keepdims=True)
        def cost(i,pos,ln,j):
            d=q[j]-pos;return (d@d)/sig**2+ WO*(1-(w[i]@v[j])**2)+ WL*np.log(l1[j]/ln)**2
        for i in range(n):
            for j in T.query_ball_point(pred[i],rad): 
                k=cost(i,pred[i],lg[i],j)
                if k<14:H.append((i,j,-1));C.append(k)
            h=w[i]*lg[i]/4
            E=[[(cost(i,pred[i]+z*h,lg[i]/2,j),j) for j in T.query_ball_point(pred[i]+z*h,rad)] for z in (1,-1)]
            E=[sorted(e)[:7] for e in E]
            for c1,j in E[0]:
                for c2,k in E[1]:
                    if j!=k and c1+c2<20:H.append((i,j,k));C.append(.6*(c1+c2)+.5+WA*np.log((a1[j]+a1[k])/(a0[i]*g))**2)
        H=np.array(H);C=np.array(C);N=len(H);r=np.r_[H[:,0],n+H[:,1],n+H[H[:,2]>=0,2]];cc=np.r_[np.arange(N),np.arange(N),np.where(H[:,2]>=0)[0]]
        M=sp.coo_matrix((np.ones(len(r)),(r,cc)),(n+m,N)).tocsr()
        # maximise coverage: reward per child and per parent covered
        hi=q.max(0)+4;lo_=q.min(0)-4;mar=np.minimum(pred-lo_,hi-pred).min(1);rw=np.where(mar<EDGE_+l0/4,0.,6.);cst=C-12*(1+(H[:,2]>=0))-rw[H[:,0]]
        res=milp(cst,constraints=LinearConstraint(M,-np.inf,1),bounds=Bounds(0,1),integrality=np.ones(N) if it==iters-1 else np.zeros(N),options={'time_limit':10})
        S=H[(res.x>.5)];par=np.full(m,-1);par[S[:,1]]=S[:,0];z=S[:,2]>=0;par[S[z,2]]=S[z,0]
        obs=np.full((n,2),np.nan);one=S[~z];obs[one[:,0]]=q[one[:,1]];two=S[z];w1,w2=a1[two[:,1],None],a1[two[:,2],None];obs[two[:,0]]=(q[two[:,1]]*w1+q[two[:,2]]*w2)/(w1+w2)
        if it<iters-1:
            ok=np.isfinite(obs[:,0])&act;K=max(10,30-3*it);tk=cKDTree(p[ok]);dd,ii=tk.query(p,k=min(K,ok.sum()));po,oo=p[ok],obs[ok]
            for i in range(n):
                X=np.c_[np.ones(ii.shape[1]),po[ii[i]]-p[i]];Y=oo[ii[i]];W=np.exp(-(dd[i]/(dd[i].max()*.7+1e-9))**2)
                for _ in range(4):
                    R=np.linalg.lstsq(X*W[:,None]**.5,Y*W[:,None]**.5,rcond=None)[0];e=np.linalg.norm(Y-X@R,axis=1);W=np.exp(-(dd[i]/(dd[i].max()*.7+1e-9))**2)/(1+(e/4)**2)
                pred[i]=R[0];jac[i]=R[1:].T
    lost=par<0
    if lost.any():par[lost]=cKDTree(pred).query(q[lost])[1]
    return par,(p,pred-p)


def outline(path):
    S = seg(np.array(Image.open(path)), **SEG); l = nd.label(nd.binary_dilation(S > 0, iterations=5))[0]; a = np.bincount(l.ravel(), S.ravel() > 0); return np.where((a >= .08 * a[1:].max())[l] & (l > 0), S, 0)


def seeded(S, pts, img):
    """each listed point gets a cell of its own"""
    lab = np.array([S[p] for p in pts.values()], int); names = list(pts); R = S.copy(); nx = S.max() + 1; name = {}
    for v in np.unique(lab):
        w = np.where(lab == v)[0]
        if v == 0:
            for q in w:
                p = pts[names[q]]; yy, xx = np.ogrid[:S.shape[0], :S.shape[1]]; m = ((yy - p[0]) ** 2 + (xx - p[1]) ** 2 < 49) & (R == 0); R[m] = nx; R[p] = nx; name[nx] = names[q]; nx += 1
        elif len(w) == 1: name[v] = names[w[0]]
        else:
            k = np.zeros(S.shape, int)
            for q in w: k[pts[names[q]]] = nx; name[nx] = names[q]; nx += 1
            sl = nd.find_objects((S == v).astype(int))[0]; sub = watershed(nd.gaussian_filter(img[sl].astype(float), 1), k[sl], mask=S[sl] == v); R[sl] = np.where(S[sl] == v, sub, R[sl])
    return R, name


def trace(job):
    d, S, LP = job; pics = sorted(glob.glob(f'{d}/minute_*.png')); S = list(S); pts = lambda n: {r['cell']: (int(r['y']), int(r['x'])) for r in csv.DictReader(open(f'{d}/{n}_cells.csv'))}
    S[0], first = seeded(S[0], pts('start'), np.array(Image.open(pics[0]))); S[0] = np.where(np.isin(S[0], list(first)), S[0], 0); S[-1], last = seeded(S[-1], pts('end'), np.array(Image.open(pics[-1])))
    fr = [rods(x) for x in S]; fam = np.array([first[i] for i in fr[0][0]]); prev = None
    for a, b in zip(fr[:-1], fr[1:]): p, prev = link(a, b, 20, LP, prev=prev); fam = fam[p]
    return {last[i]: str(f) for i, f in zip(fr[-1][0], fam) if i in last}


if __name__ == '__main__':
    F = sorted(glob.glob(f'{sys.argv[1]}/film_*')); ans = {}
    with ProcessPoolExecutor(4) as ex:
        S = list(ex.map(outline, [p for d in F for p in sorted(glob.glob(f'{d}/minute_*.png'))])); T = list(ex.map(trace, [(d, S[11 * i:11 * i + 11], LP) for i, d in enumerate(F) for LP in SETTINGS]))
    for i, d in enumerate(F): V = T[5 * i:5 * i + 5]; ans[os.path.basename(d)] = {e: Counter(v[e] for v in V if e in v).most_common(1)[0][0] for e in V[0]}
    json.dump(ans, open(sys.argv[2], 'w'), indent=0)

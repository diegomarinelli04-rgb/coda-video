import numpy as np, ctypes as ct, cv2, os
from scipy.ndimage import gaussian_filter
import scipy.sparse as sp
from skimage.measure import marching_cubes
W,H=1080,1920;L=ct.CDLL('./r8.so');fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));ip=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_int));ca=np.ascontiguousarray
P0=np.fromfile('P.bin','f4').reshape(-1,3);NP=len(P0);R=.90;Y0=4.62
def lathe(p,n=300,close=False):
    p=np.array(p,'f8');k=len(p);t=np.arange(n)*2*np.pi/n;d=np.gradient(p,axis=0)
    if close: d[0]=d[-1]=p[1]-p[-2]
    nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    f=lambda q:np.stack([q[:,None,0]*np.cos(t),np.repeat(q[:,None,1],n,1),q[:,None,0]*np.sin(t)],-1).reshape(-1,3).astype('f4')
    a,b=np.meshgrid(np.arange(k-1),np.arange(n),indexing='ij');A=a.ravel()*n;B=b.ravel();C=(B+1)%n
    return f(p),f(nn),np.concatenate([np.stack([A+B,A+C,A+n+B],1),np.stack([A+C,A+n+C,A+n+B],1)])
arc=lambda cx,cy,r,a,b,n:[(cx+r*np.cos(t),cy+r*np.sin(t)) for t in np.radians(np.linspace(a,b,n))]
from pre import PROF,RT,RM
S=[];v,n,f=lathe(PROF,n=360);S.append((v,n,f,0))
o=0;vv,nn,ff,mmm=[],[],[],[]
for v,n,f,m in S: vv.append(v);nn.append(n);ff.append(f+o);mmm.append(np.full(len(v),m,'i4'));o+=len(v)
SV,SN_,SF,SM=ca(np.concatenate(vv)),ca(np.concatenate(nn)),ca(np.concatenate(ff).astype('i4')),ca(np.concatenate(mmm))
IRR=None
def setup(ns=64):
    global IRR
    if os.path.exists('irr.npy'):
        q=np.zeros((H,W,3),'f4');L.statics(fp(SV),fp(SN_),ip(SM),len(SV),ip(SF),len(SF),0,0,ns,fp(q));IRR=np.load('irr.npy')
    else:
        import multiprocessing as mp
        def go(a,b,fn): q=np.zeros((H,W,3),'f4');L.statics(fp(SV),fp(SN_),ip(SM),len(SV),ip(SF),len(SF),a,b,ns,fp(q));np.save(fn,q)
        ps=[mp.get_context('fork').Process(target=go,args=x) for x in ((0,1330,'ia.npy'),(1330,H,'ib.npy'))];[p.start() for p in ps];[p.join() for p in ps]
        q=np.load('ia.npy')+np.load('ib.npy');m=(q.sum(-1)>0).astype('f4')
        # toglie la grana senza attraversare i bordi
        d=q.copy()
        for _ in range(5): d=cv2.bilateralFilter(d,11,.14,4.5)
        IRR=ca(d.astype('f4'));np.save('irr.npy',IRR);z=np.zeros((H,W,3),'f4');L.statics(fp(SV),fp(SN_),ip(SM),len(SV),ip(SF),len(SF),0,0,ns,fp(z))
    L.setirr(fp(IRR));L.plate()
CS=.036;GO=np.array([-1.98,.12,-1.98]);GS=(110,146,110)
def surf(P,sg=1.45,iso=.36):
    q=(P-GO)/CS;q=q[((q>1)&(q<np.array(GS)-2)).all(1)];i=q.astype(int);f=q-i;g=np.zeros(np.prod(GS))
    for d in range(8):
        e=np.array([d&1,d>>1&1,d>>2&1]);w=np.prod(np.where(e,f,1-f),1);j=i+e;g+=np.bincount((j[:,0]*GS[1]+j[:,1])*GS[2]+j[:,2],w,len(g))
    g=gaussian_filter(g.reshape(GS).astype('f4'),sg)/(NP/(2*np.pi**2*RT*(RM-.018)**2)*CS**3);g=np.minimum(g,1.0)
    g=gaussian_filter(g,.8)
    if g.max()<=iso: return None
    v,f,_,_=marching_cubes(g,iso);v=(v*CS+GO).astype('f4');f=f.astype('i4');n=len(v)
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);A=sp.csr_matrix((np.ones(len(e),'f4'),(e[:,0],e[:,1])),(n,n));A=sp.diags((1/np.maximum(np.asarray(A.sum(1)).ravel(),1)).astype('f4'))@A
    for _ in range(6): v=v+.6*(A@v-v);v=v-.62*(A@v-v)
    v=v.astype('f4');N=np.zeros((n,3));c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):
        for a in range(3): N[:,a]+=np.bincount(f[:,k],c[:,a],n)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    for _ in range(4): N=.4*N+.6*(A@N)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    if (N*(g_grad(g,v))).sum()>0: N=-N
    return v,N.astype('f4'),f
def g_grad(g,v):
    s=v[::max(1,len(v)//2000)];q=((s-GO)/CS).round().astype(int);q=np.clip(q,1,np.array(GS)-2);o=np.zeros_like(v);o[::max(1,len(v)//2000)]=np.stack([g[q[:,0]+1,q[:,1],q[:,2]]-g[q[:,0]-1,q[:,1],q[:,2]],g[q[:,0],q[:,1]+1,q[:,2]]-g[q[:,0],q[:,1]-1,q[:,2]],g[q[:,0],q[:,1],q[:,2]+1]-g[q[:,0],q[:,1],q[:,2]-1]],1);return o
def _tor(n=260,m=130):
    a=np.arange(n)*2*np.pi/n;b=np.arange(m)*2*np.pi/m;A,B_=np.meshgrid(a,b,indexing='ij');N=np.stack([np.cos(B_)*np.cos(A),np.sin(B_),np.cos(B_)*np.sin(A)],-1).reshape(-1,3);V=N*RM+np.stack([RT*np.cos(A),0*A,RT*np.sin(A)],-1).reshape(-1,3)
    i,j=np.meshgrid(np.arange(n),np.arange(m),indexing='ij');i=i.ravel();j=j.ravel();p=lambda x,y:(x%n)*m+y%m
    return V,N,np.concatenate([np.stack([p(i,j),p(i+1,j),p(i,j+1)],1),np.stack([p(i+1,j),p(i+1,j+1),p(i,j+1)],1)]).astype('i4')
TV,TN,TF=_tor()
def torus(y,tx=0.,tz=0.):
    cx,sx,cz,sz=np.cos(tx),np.sin(tx),np.cos(tz),np.sin(tz);R_=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return ca((TV@R_.T+[0,y,0]).astype('f4')),ca((TN@R_.T).astype('f4')),TF
GOLD=np.array([.98,.62,.50],'f4')
def render(m,col=GOLD):
    o=np.empty((H,W,3),'u1')
    if m is None: m=(np.zeros((1,3),'f4'),np.zeros((1,3),'f4'),np.zeros((0,3),'i4'))
    v,n,f=map(ca,m);L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(v),fp(n),len(v),ip(f),len(f),fp(col));return o
load=lambda f:(lambda a:a[:len(a)//(NP*3)*NP*3].reshape(-1,NP,3))(np.memmap(f,'i2','r'));dec=lambda a:a.astype('f4')/9000+np.array([0,3,0],'f4')

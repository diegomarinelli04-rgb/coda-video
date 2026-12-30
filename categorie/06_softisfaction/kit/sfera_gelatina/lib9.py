import numpy as np,ctypes as ct,cv2,os
import scipy.sparse as sp
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
from pre import PROF,HB,YF,YC,RS,DX
W,H=1080,1920;L=ct.CDLL('./r9.so');fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));ip=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_int));ca=np.ascontiguousarray
def lathe(p,n=300):
    p=np.array(p,'f8');k=len(p);t=np.arange(n)*2*np.pi/n;d=np.gradient(p,axis=0);nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    f=lambda q:np.stack([q[:,None,0]*np.cos(t),np.repeat(q[:,None,1],n,1),q[:,None,0]*np.sin(t)],-1).reshape(-1,3).astype('f4')
    a,b=np.meshgrid(np.arange(k-1),np.arange(n),indexing='ij');A=a.ravel()*n;B=b.ravel();C=(B+1)%n
    return f(p),f(nn),np.concatenate([np.stack([A+B,A+C,A+n+B],1),np.stack([A+C,A+n+C,A+n+B],1)])
v,n,f=lathe(PROF,360);SV,SN_,SF=ca(v),ca(n),ca(f.astype('i4'));SM=np.zeros(len(SV),'i4')
def setup(ns=100):
    if os.path.exists('irr.npy'): q=np.zeros((H,W,3),'f4');L.statics(fp(SV),fp(SN_),ip(SM),len(SV),ip(SF),len(SF),0,0,ns,fp(q));I=np.load('irr.npy')
    else:
        q=np.zeros((H,W,3),'f4');L.statics(fp(SV),fp(SN_),ip(SM),len(SV),ip(SF),len(SF),0,H,ns,fp(q));I=q
        z=(I.sum(-1)==0).astype('u1');J=np.dstack([cv2.medianBlur(I[...,c],5) for c in range(3)]);J=np.where((J.sum(-1)==0)[...,None],cv2.dilate(I,np.ones((5,5))),J);I=np.where(z[...,None]>0,J,I).astype('f4')
        for _ in range(5): I=cv2.bilateralFilter(I,11,.14,4.5)
        np.save('irr.npy',I)
    I=ca(I.astype('f4'));setup.I=I;L.setirr(fp(I));L.plate()
VR=np.fromfile('V.bin','f4').reshape(-1,3);FR=ca(np.load('F.npy').astype('i4'));NV=len(VR)
_e=np.concatenate([FR[:,[0,1]],FR[:,[1,2]],FR[:,[2,0]]]);AD=sp.csr_matrix((np.ones(len(_e),'f4'),(_e[:,0],_e[:,1])),(NV,NV));AD=sp.diags((1/np.asarray(AD.sum(1)).ravel()).astype('f4'))@AD
def normals(v,f,A,it=2):
    N=np.zeros((len(v),3));c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):
        for a in range(3): N[:,a]+=np.bincount(f[:,k],c[:,a],len(v))
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    for _ in range(it): N=.5*N+.5*(A@N)
    return (N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)).astype('f4')
def soft(v,sm=3):   # superficie materiale: i vertici seguono la simulazione
    v=v.copy()
    for _ in range(sm): v=v+.45*(AD@v-v);v=v-.46*(AD@v-v)
    v=v.astype('f4');return v,normals(v,FR,AD),FR
CS=.036;GO=np.array([-2.42,-.80,-2.42]);GS=(135,112,135)
def surf(P,iso=.40,n0=None):
    P=P[P[:,1]>-.54];q=(P-GO)/CS;q=q[((q>1)&(q<np.array(GS)-2)).all(1)];i=q.astype(int);f=q-i;g=np.zeros(np.prod(GS))
    for d in range(8):
        e=np.array([d&1,d>>1&1,d>>2&1]);w=np.prod(np.where(e,f,1-f),1);j=i+e;g+=np.bincount((j[:,0]*GS[1]+j[:,1])*GS[2]+j[:,2],w,len(g))
    g=gaussian_filter(g.reshape(GS).astype('f4'),1.7)/n0;g=gaussian_filter(np.minimum(g,1.0),.9)
    v,f,_,_=marching_cubes(g,iso);v=(v*CS+GO).astype('f4');f=f.astype('i4');n=len(v)
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);A=sp.csr_matrix((np.ones(len(e),'f4'),(e[:,0],e[:,1])),(n,n));A=sp.diags((1/np.maximum(np.asarray(A.sum(1)).ravel(),1)).astype('f4'))@A
    for _ in range(9): v=v+.6*(A@v-v);v=v-.62*(A@v-v)
    r=np.hypot(v[:,0],v[:,2]);v[:,1]=np.where(r<1.6,np.maximum(v[:,1],YF+.002),v[:,1]);v=v.astype('f4');N=normals(v,f,A,4)
    k=len(v)//2;c=np.einsum('ij,ij->i',N,v-[0,1.2,0]).mean()
    if c<0: N=-N
    return v,N,ca(f)
P0=np.fromfile('P.bin','f4').reshape(-1,3);NP=len(P0);PV=float([l for l in open('n.h') if 'PVOL' in l][0].split()[2].rstrip('f\n'));N0=CS**3/PV
def load(f):
    if not os.path.getsize(f): return None
    k=np.fromfile(f+'.k','f4').reshape(-1,8);n=NP if '100' in f else NV;a=np.memmap(f,'i2','r');m=len(a)//(n*3);m=min(m,len(k));return a[:m*n*3].reshape(m,n,3),k[:m]
dec=lambda a:a.astype('f4')/9000+np.array([0,3,0],'f4')
def render(m,col,ball,milk=.38):
    o=np.empty((H,W,3),'u1');v,n,f=map(ca,m);L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(v),fp(n),len(v),ip(f),len(f),fp(np.array(col,'f4')),fp(np.array(ball,'f4')),ct.c_float(milk));return o
hx=lambda h:((np.array([int(h[i:i+2],16) for i in(0,2,4)])/255.)**2.2)

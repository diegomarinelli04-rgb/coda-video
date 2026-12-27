"""Pista = lista di pezzi. Unita: larghezza schermo ~4.9. x -2.3..2.3, y 0..8.6 (alto), z 0 (muro)..0.66."""
import numpy as np
W0,ZW=.0,.66;T=.055   # spessore mezza tavola
class Track:
    def __init__(s): s.P=[];s.pin=None
    def box(s,cx,cy,ang,hl,ht,z0,z1,mat,rd=.018): s.P.append(('b',cx,cy,ang,hl,ht,z0,z1,rd,mat));return s
    def ramp(s,x0,y0,x1,y1,mat=0,lip=True):      # y = piano su cui rotola
        a=np.arctan2(y1-y0,x1-x0);hl=np.hypot(x1-x0,y1-y0)/2;cx,cy=(x0+x1)/2,(y0+y1)/2;n=np.array([-np.sin(a),np.cos(a)]);n*=np.sign(n[1])
        s.box(cx-n[0]*T,cy-n[1]*T,a,hl,T,W0,ZW,mat)
        if lip: s.box(cx+n[0]*.02,cy+n[1]*.02,a,hl,.055,ZW-.045,ZW,mat)
        return s
    def stop(s,x,y0,y1,mat=0): return s.box(x,(y0+y1)/2,np.pi/2,(y1-y0)/2,.045,W0,ZW,mat)
    def tunnel(s,x0,y0,x1,y1,t0,t1,mat=2):       # copre la rampa tra le frazioni t0..t1
        a=np.arctan2(y1-y0,x1-x0);L=np.hypot(x1-x0,y1-y0);tm=(t0+t1)/2;s.P.append(('t',x0+(x1-x0)*tm,y0+(y1-y0)*tm,a,L*(t1-t0)/2,.425,.375,.33,.015,mat));return s
    def peg(s,x,y,r=.055,mat=3): s.P.append(('c',x,y,r,W0,ZW-.02,.015,mat));return s
    def pegs(s,x0,x1,y0,y1,dx,dy):
        k=0;y=y1
        while y>=y0-1e-6:
            for x in np.arange(x0+(dx/2 if k%2 else 0),x1+1e-6,dx): s.peg(x,y)
            y-=dy;k+=1
        return s
    def gate(s,x,y): s.pin=(x,y);return s
def sdf(tr,h=.0165,pin=True):
    """griglia di distanze (float32) + materiale"""
    lo=np.array([-2.75,-.35,-.05]);hi=np.array([2.75,9.0,.80]);n=np.ceil((hi-lo)/h).astype(int);D=np.full(n,.30,'f4');M=np.zeros(n,'u1');ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]
    P=list(tr.P)
    if pin and tr.pin: P.append(('c',tr.pin[0],tr.pin[1],.045,W0,ZW-.02,.015,3))
    for p in P:
        if p[0]=='c': bx=(p[1]-p[3],p[1]+p[3],p[2]-p[3],p[2]+p[3])
        else:
            c,s_=abs(np.cos(p[3])),abs(np.sin(p[3]));ht=p[5];ex=c*p[4]+s_*ht;ey=s_*p[4]+c*ht;bx=(p[1]-ex,p[1]+ex,p[2]-ey,p[2]+ey)
        m=.3;i0,i1=np.searchsorted(ax[0],[bx[0]-m,bx[1]+m]);j0,j1=np.searchsorted(ax[1],[bx[2]-m,bx[3]+m])
        if i1<=i0 or j1<=j0: continue
        X,Y=np.meshgrid(ax[0][i0:i1],ax[1][j0:j1],indexing='ij');Z=ax[2][None,None,:]
        if p[0]=='c':
            _,cx,cy,r,z0,z1,rd,mat=p;q=(np.hypot(X-cx,Y-cy)-r+rd)[...,None];w=np.maximum(z0-.1-Z,Z-z1)+rd;d=np.minimum(np.maximum(q,w),0)+np.sqrt(np.maximum(q,0)**2+np.maximum(w,0)**2)-rd
        else:
            cx,cy,a=p[1:4];u=(X-cx)*np.cos(a)+(Y-cy)*np.sin(a);v=-(X-cx)*np.sin(a)+(Y-cy)*np.cos(a)
            if np.cos(a)<0: v=-v
            if p[0]=='b':
                _,_,_,_,hl,ht,z0,z1,rd,mat=p;q0=(np.abs(u)-hl+rd)[...,None];q1=(np.abs(v)-ht+rd)[...,None];w=np.maximum((z0-.1)-Z,Z-z1)+rd
                d=np.minimum(np.maximum(np.maximum(q0,q1),w),0)+np.sqrt(np.maximum(q0,0)**2+np.maximum(q1,0)**2+np.maximum(w,0)**2)-rd
            else:
                _,_,_,_,hl,ro,ri,zc,rd,mat=p;R=np.sqrt(v[...,None]**2+(Z-zc)**2);d=np.maximum(np.maximum(R-ro,ri-R),np.maximum((np.abs(u)-hl)[...,None],(-.03-v)[...,None]))
        d=np.broadcast_to(d,(i1-i0,j1-j0,n[2]));S=D[i0:i1,j0:j1];k=d<S;S[k]=d[k];M[i0:i1,j0:j1][k]=mat
    return D,M,lo,h
def mesh(tr,pin=True):
    from skimage.measure import marching_cubes
    D,M,lo,h=sdf(tr,pin=pin);v,f,_,_=marching_cubes(D,0.0);g=np.gradient(D,h);q=np.clip(v,0,np.array(D.shape)-1.001);i=q.astype(int);t=q-i;N=np.zeros_like(v)
    for k in range(8):
        e=np.array([k&1,k>>1&1,k>>2&1]);w=np.prod(np.where(e,t,1-t),1);j=i+e
        for a in range(3): N[:,a]+=w*g[a][j[:,0],j[:,1],j[:,2]]
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;r=v.round().astype(int);mt=M[r[:,0],r[:,1],r[:,2]].astype('i4');V=v*h+lo
    k=(V[f][:,:,2]>-.01).any(1);f=f[k]      # via cio che sta dietro il muro
    n0=len(V);q=30.;V=np.r_[V,[[-q,-q,0],[q,-q,0],[q,q,0],[-q,q,0]]];N=np.r_[N,np.tile([0,0,1.],(4,1))];mt=np.r_[mt,[1]*4];f=np.r_[f,[[n0,n0+1,n0+2],[n0,n0+2,n0+3]]]
    c=lambda a,t:np.ascontiguousarray(a.astype(t));return c(V,'f4'),c(N,'f4'),c(f,'i4'),c(mt,'i4')

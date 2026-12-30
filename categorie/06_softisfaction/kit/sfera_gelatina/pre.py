import numpy as np
DX=.060;PPC=5.;HB=np.array([1.19,.74,1.19]);RB=.27;YF=.90;YC=YF+HB[1];ROT=np.radians(33);RS=.56   # mezzi lati, smusso, piano, centro, rotazione, raggio sfera
def chaikin(p,it=4):
    p=np.array(p,float)
    for _ in range(it): q=np.empty((2*len(p)-2,2));q[0::2]=p[:-1]*.75+p[1:]*.25;q[1::2]=p[:-1]*.25+p[1:]*.75;p=np.r_[p[:1],q,p[-1:]]
    return p
PROF=chaikin([(1.98,-6),(1.98,.5),(1.98,1.08),(1.90,1.12),(1.80,1.10),(1.74,.93),(1.62,YF),(1.2,YF),(.6,YF),(.0,YF)]);PROF[-1]=(1e-3,YF)
def sdf2(r,y):
    a,b=PROF[:-1],PROF[1:];v=b-a;L=(v*v).sum(1)+1e-12;p=np.stack([r,y],-1)[...,None,:]-a;t=np.clip((p*v).sum(-1)/L,0,1);d=p-t[...,None]*v;l=np.sqrt((d*d).sum(-1));i=l.argmin(-1)
    D=np.take_along_axis(l,i[...,None],-1)[...,0];n=np.take_along_axis(d,i[...,None,None],-2)[...,0,:]/(D[...,None]+1e-9)
    rs,ys=PROF[::-1,0],PROF[::-1,1];h=np.interp(r,rs,ys);ins=(y<h)&(r<1.98);s=np.where(ins,-1,1);return D*s,n*s[...,None]
def Ry(p): c,s=np.cos(ROT),np.sin(ROT);return p@np.array([[c,0,-s],[0,1,0],[s,0,c]])
def box(n=92):
    u=np.linspace(-1,1,n);u=np.sign(u)*(1-(1-np.abs(u))**1.25);V=[];F=[];o=0
    for ax in range(3):
        for s in(-1,1):
            a,b=np.meshgrid(u,u,indexing='ij');p=np.zeros((n,n,3));p[...,ax]=s;p[...,(ax+1)%3]=a;p[...,(ax+2)%3]=b;i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij');k=(i*n+j).ravel()+o
            f=np.concatenate([np.stack([k,k+n,k+1],1),np.stack([k+n,k+n+1,k+1],1)]);F.append(f if s>0 else f[:,::-1]);V.append(p.reshape(-1,3));o+=n*n
    V=np.concatenate(V);F=np.concatenate(F);_,i,inv=np.unique(np.round(V*1e5).astype(np.int64),axis=0,return_index=True,return_inverse=True);V=V[i]*HB;F=inv.ravel()[F]
    q=np.clip(V,-(HB-RB),HB-RB);d=V-q;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12;V=q+d*RB;return Ry(V)+[0,YC,0],F.astype('i4')
if __name__=='__main__':
    N=int(8*HB.prod()*PPC/DX**3);g=1.2207440846;k=np.arange(N);q=np.stack([(.5+k/g)%1,(.5+k/g**2)%1,(.5+k/g**3)%1],1)*2*HB-HB
    c=np.clip(q,-(HB-RB),HB-RB);P=q[np.linalg.norm(q-c,axis=1)<RB-.012];P=(Ry(P)+[0,YC,0]).astype('f4');P.tofile('P.bin');V,F=box();V.astype('f4').tofile('V.bin');np.save('F.npy',F)
    r=np.arange(300)*.01;y=np.arange(620)*.01-.2;D,n=sdf2(*np.meshgrid(r,y,indexing='ij'));np.concatenate([D[...,None],n],-1).astype('f4').tofile('sdf.bin')
    open('n.h','w').write(f"#define NP {len(P)}\n#define NV {len(V)}\n#define PVOL {8*HB.prod()/N:.8e}f\n#define DX {DX}f\n#define RS {RS}f\n#define YTOP {YF+2*HB[1]}f\n#define YF {YF}f\n");print(len(P),len(V),len(F))

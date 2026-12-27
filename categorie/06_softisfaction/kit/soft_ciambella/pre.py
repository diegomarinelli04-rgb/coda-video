import numpy as np
RT,RM=.72,.34;DX=.047;PPC=7.5;Y0=4.62
def chaikin(p,it=4):
    p=np.array(p,float)
    for _ in range(it): q=np.empty((2*len(p)-2,2));q[0::2]=p[:-1]*.75+p[1:]*.25;q[1::2]=p[:-1]*.25+p[1:]*.75;p=np.r_[p[:1],q,p[-1:]]
    return p
PROF=chaikin([(1.90,-6),(1.90,.9),(1.90,1.50),(1.72,1.54),(1.65,1.42),(1.58,1.05),(1.42,.84),(1.08,.80),(.90,1.02),(.60,1.96),(.18,3.25),(.115,3.50),(.0,3.52)])
PROF[-1]=(1e-3,PROF[-1][1])
def sdf2(r,y):
    a,b=PROF[:-1],PROF[1:];v=b-a;L=(v*v).sum(1)+1e-12;p=np.stack([r,y],-1)[...,None,:]-a;t=np.clip((p*v).sum(-1)/L,0,1);d=p-t[...,None]*v;l=np.sqrt((d*d).sum(-1));i=l.argmin(-1)
    D=np.take_along_axis(l,i[...,None],-1)[...,0];n=np.take_along_axis(d,i[...,None,None],-2)[...,0,:]/(D[...,None]+1e-9)
    rs,ys=PROF[::-1,0],PROF[::-1,1];h=np.interp(r,rs,ys);ins=(y<h)&(r<1.9);s=np.where(ins,-1,1);return D*s,n*s[...,None]
if __name__=='__main__':
    ex=np.array([2*(RT+RM),2*RM,2*(RT+RM)]);N=int(ex.prod()*PPC/DX**3);g=1.2207440846;k=np.arange(N);q=np.stack([(.5+k/g)%1,(.5+k/g**2)%1,(.5+k/g**3)%1],1)*ex-ex/2
    P=q[np.hypot(np.hypot(q[:,0],q[:,2])-RT,q[:,1])<RM-.018].astype('f4');P.tofile('P.bin')
    r=np.arange(300)*.01;y=np.arange(620)*.01-.2;D,n=sdf2(*np.meshgrid(r,y,indexing='ij'));np.concatenate([D[...,None],n],-1).astype('f4').tofile('sdf.bin')
    open('n.h','w').write(f"#define NP {len(P)}\n#define PVOL {ex.prod()/N:.8e}f\n#define DX {DX}f\n")
    ys=np.linspace(4.4,1,3000);d=sdf2(np.full(3000,RT),ys)[0]-RM;yc=ys[np.argmax(d<0)];print(len(P),'contatto',yc);np.save('yc.npy',yc)

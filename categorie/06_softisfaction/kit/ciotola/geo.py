import numpy as np
A_,B_=1.773,.598
h=lambda r:A_-B_/r
def chaikin(p,it=3):
    p=np.array(p,float)
    for _ in range(it): q=np.empty((2*len(p)-2,2));q[0::2]=p[:-1]*.75+p[1:]*.25;q[1::2]=p[:-1]*.25+p[1:]*.75;p=np.r_[p[:1],q,p[-1:]]
    return p
rs=np.linspace(1.84,.44,46)
foot=chaikin([(0.9,-.10),(1.12,-.10),(1.16,.02),(1.10,.10),(1.45,.42),(1.90,1.05),(2.10,1.50),(2.13,1.68),(2.05,1.76),(1.97,1.70),(1.92,1.55),(1.84,h(1.84))])
hole=chaikin([(.44,h(.44)),(.385,.12),(.345,-.05),(.33,-.35),(.33,-1.2)])
PROF=np.r_[foot,np.stack([rs[1:-1],h(rs[1:-1])],1),hole]
# scivolo: canale a mezza luna, tangente al bordo
RC=1.70;PH=np.radians(148);EX=np.array([RC*np.cos(PH),0,-RC*np.sin(PH)]);D=np.array([-np.sin(PH)*-1*-1,0,0.])
rad=EX/RC;D=np.array([rad[2],0,-rad[0]]);  # tangente
if D[2]<0: D=-D
SL=.030;YE=1.86;LC=11.
def lathe(p,n=420):
    k=len(p);t=np.arange(n)*2*np.pi/n;d=np.gradient(p,axis=0);nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    f=lambda q:np.stack([q[:,None,0]*np.cos(t),np.repeat(q[:,None,1],n,1),q[:,None,0]*np.sin(t)],-1).reshape(-1,3)
    a,b=np.meshgrid(np.arange(k-1),np.arange(n),indexing='ij');A=a.ravel()*n;B=b.ravel();C=(B+1)%n
    return f(p),f(nn),np.concatenate([np.stack([A+B,A+C,A+n+B],1),np.stack([A+C,A+n+C,A+n+B],1)])
def chute(ri=.215,ro=.30,m=26):
    # sezione: semicerchio interno + esterno, chiusa
    a=np.linspace(np.pi*1.0,np.pi*2.0,m);inn=np.stack([ri*np.cos(a),ri*np.sin(a)],1);b=np.linspace(np.pi*2,np.pi,m);out=np.stack([ro*np.cos(b),ro*np.sin(b)],1);c=lambda x:np.stack([x+.5*(ro-ri)*(1+np.cos(q)) if 0 else 0 for q in [0]])
    capR=[((ri+ro)/2+(ro-ri)/2*np.cos(t),(ro-ri)/2*np.sin(t)) for t in np.linspace(np.pi,0,8)[1:-1]];capL=[(-(ri+ro)/2+(ro-ri)/2*np.cos(t),(ro-ri)/2*np.sin(t)) for t in np.linspace(np.pi,0,8)[1:-1]]
    sec=np.r_[inn,capR,out,capL];sec=np.r_[sec,sec[:1]];d=np.gradient(sec,axis=0);d[0]=d[-1]=sec[1]-sec[-2];nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)
    cen=sec-np.array([0,-0.0])
    side=np.array([D[2],0,-D[0]]);L=np.r_[np.linspace(0,.4,5),np.linspace(.8,LC,40)];V=[];N=[]
    for s in L:
        o=EX-D*s+np.array([0,YE+ri+SL*s,0]);V.append(o+sec[:,:1]*side+sec[:,1:]*np.array([0,1,0]));N.append(nn[:,:1]*side+nn[:,1:]*np.array([0,1,0]))
    k=len(sec);V=np.concatenate(V);N=np.concatenate(N);a,b=np.meshgrid(np.arange(len(L)-1),np.arange(k-1),indexing='ij');A=a.ravel()*k;B=b.ravel();F=np.concatenate([np.stack([A+B,A+B+1,A+k+B],1),np.stack([A+B+1,A+k+B+1,A+k+B],1)])
    # testa dello scivolo (chiude lo spessore)
    n0=len(V);V=np.r_[V,V[:k]];N=np.r_[N,np.repeat(D[None],k,0)];mm=m;f=[]
    for i in range(m-1): f+= [(n0+i,n0+i+1,n0+(2*m+6-1)-i-0),(n0+i+1,n0+(2*m+6-1)-i-1,n0+(2*m+6-1)-i)]
    return V,N,np.r_[F,np.array(f)]
def build():
    P=[];v,n,f=lathe(PROF);P.append((v,n,f,0));v,n,f=chute();P.append((v,n,f,2))
    q=14.;P.append((np.array([[-q,-.10,-q],[q,-.10,-q],[q,-.10,q],[-q,-.10,q]]),np.tile([0,1.,0],(4,1)),np.array([[0,1,2],[0,2,3]]),1))
    o=0;V,N,F,M=[],[],[],[]
    for v,n,f,m in P: V.append(v);N.append(n);F.append(f+o);M.append(np.full(len(v),m));o+=len(v)
    c=lambda l,t:np.ascontiguousarray(np.concatenate(l).astype(t));return c(V,'f4'),c(N,'f4'),c(F,'i4'),c(M,'i4')
if __name__=='__main__':
    # tabella (distanza, normale) della ciotola per la fisica
    a,b=PROF[:-1],PROF[1:];v=b-a;L2=(v*v).sum(1)+1e-12;r,y=np.meshgrid(np.arange(260)*.01,np.arange(340)*.01-1.2,indexing='ij');p=np.stack([r,y],-1)[...,None,:]-a;t=np.clip((p*v).sum(-1)/L2,0,1);d=p-t[...,None]*v;l=np.sqrt((d*d).sum(-1));i=l.argmin(-1);D_=np.take_along_axis(l,i[...,None],-1)[...,0];n=np.take_along_axis(d,i[...,None,None],-2)[...,0,:]/(D_[...,None]+1e-9)
    np.concatenate([D_[...,None],n],-1).astype('f4').tofile('sdf.bin');print('fine scivolo',EX,'dir',D);np.array([*EX,*D,YE,SL,LC],'f4').tofile('ch.bin')

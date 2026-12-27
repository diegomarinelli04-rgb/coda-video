import numpy as np,ctypes as ct,cv2,os,geo
W,H=1080,1920;L=ct.CDLL('./r10.so');fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));ip=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_int))
V_,N_,F_,M_=geo.build();L.setscene(fp(V_),fp(N_),ip(M_),len(V_),ip(F_),len(F_))
def par(fn,shape,n,out):
    import multiprocessing as mp
    bs=[mp.RawArray('f',int(np.prod(s))) for s in shape];arr=[np.frombuffer(b,'f4').reshape(s) for b,s in zip(bs,shape)]
    ctx=mp.get_context('fork');q=ctx.Value('i',0);st=24
    def w():
        while 1:
            with q.get_lock(): a=q.value;q.value+=st
            if a>=n: return
            fn(a,min(n,a+st),arr)
    ps=[ctx.Process(target=w) for _ in range(2)];[p.start() for p in ps];[p.join() for p in ps];return [np.array(a) for a in arr]
def bake(ns=100):
    ind,=par(lambda a,b,o:L.indirect(a,b,ns,fp(o[0])),[(H//2,W//2,8)],H//2,None)
    d=ind[...,:3].copy()
    for _ in range(3): d=cv2.bilateralFilter(d,9,.10,3)
    ind=ind.copy();ind[...,:3]=d;ind=np.ascontiguousarray(ind)
    r=par(lambda a,b,o:L.plate(a,b,fp(ind),*[fp(x) for x in o]),[(H,W,3),(H,W,3),(H,W,6),(H,W)],H,None);np.savez('plate.npz',*r);return r
def leaves(seed,n,size,blur,asp):
    G=1024;rng=np.random.default_rng(seed);S=2;im=np.zeros((G*S,G*S),'u1')
    for b in range(n):   # rametti con foglie ai lati
        x,y=rng.uniform(0,G*S,2);a=rng.uniform(0,6.28);k=int(rng.integers(5,10));st=size*S*.62;cu=rng.uniform(-.09,.09)
        for j in range(k):
            x+=np.cos(a)*st;y+=np.sin(a)*st;a+=cu;s=size*S*(1-.45*j/k)*rng.uniform(.8,1.1)
            for sd in (-1,1) if j<k-1 else (0,):
                b_=a+sd*rng.uniform(.65,1.0);u=np.linspace(-1,1,22);w=asp*np.maximum(1-u*u,0)**.8*(1-.25*u);P=np.r_[np.stack([u+1.02,w],1),np.stack([u+1.02,-w],1)[::-1]]*s*.62;R=np.array([[np.cos(b_),np.sin(b_)],[-np.sin(b_),np.cos(b_)]]);P=P@R+[x,y]
                for dx in (-G*S,0,G*S):
                    for dy in (-G*S,0,G*S):
                        Q=P+[dx,dy]
                        if Q.max(0).min()<0 or Q.min(0).max()>G*S: continue
                        cv2.fillPoly(im,[Q.round().astype('i4')],255,cv2.LINE_AA)
    g=cv2.resize(im,(G,G),interpolation=cv2.INTER_AREA).astype('f4')/255;g=np.tile(g,(3,3));g=cv2.GaussianBlur(g,(0,0),blur)[G:2*G,G:2*G];return g
G1=np.ascontiguousarray(1-.93*leaves(5,20,74,5.0,.34)).astype('f4');G2=np.ascontiguousarray(1-.80*leaves(11,13,120,13.,.36)).astype('f4')
PL=None
def setup():
    global PL,CO
    if not os.path.exists('plate.npz'): bake()
    z=np.load('plate.npz');PL=[np.ascontiguousarray(z[k]) for k in z.files];L.setplate(*[fp(a) for a in PL],fp(G1),fp(G2))
    c=np.abs(1/PL[3]-1/10.1)*10.1;c=cv2.GaussianBlur(c,(0,0),14);CO=np.clip((c-.085)/.17,0,1).astype('f4')

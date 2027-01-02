import numpy as np,ctypes as ct,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:np.ascontiguousarray(a,'f4').ctypes.data_as(ct.POINTER(F));NC=12
M=np.fromfile('meta.bin','f4').reshape(-1,16);NF=len(M);B=np.fromfile('balls.bin','f4').reshape(-1,NC);cn=M[:,1].astype(int);off=np.r_[0,np.cumsum(cn)];E=np.fromfile('ev.bin','f4').reshape(-1,5)
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z);_c={};HEAD="DON'T POP THE BUBBLE"
# scoppi: goccioline che volano e pellicola che si ritira. posizione dal fotogramma prima
rng=np.random.default_rng(8);DR=[];RG=[]
def _pos(T,x,r):
    i=max(0,int(T*60)-1);b=B[off[i]:off[i+1]]
    if not len(b): return 540.,1075.
    j=np.argmin(abs(b[:,0]-x)+2*abs(np.sqrt(b[:,2]*b[:,3])-r));return float(b[j,0]),float(b[j,1])
for T,ty,x,r,n in E:
    if int(ty) not in(2,9): continue
    X,Y=_pos(T,x,r);k=int(np.clip(r*.42,7,46));a=rng.uniform(0,6.283,k);v=rng.uniform(.6,3.4,k)*(70+r*1.9)
    for q in range(k): DR.append((T,X+np.cos(a[q])*r*.92,Y+np.sin(a[q])*r*.92,np.cos(a[q])*v[q],np.sin(a[q])*v[q],rng.uniform(1.2,2.2+r*.032),rng.uniform(.25,.7),rng.random()))
    RG.append((T,X,Y,r,.42 if ty==9 else .85))
DR=np.array(DR);RG=np.array(RG)
def fx(t):
    o=[];d=DR[(DR[:,0]<=t)&(DR[:,0]+DR[:,6]>t)]
    for T,x,y,vx,vy,r,l,c in d:
        u=t-T;k=(1-np.exp(-4.5*u))/4.5;o.append((x+vx*k,y+vy*k+60*u*u,r*(1-.5*u/l),min(1,(1-u/l)*1.8),c))
    for T,x,y,r,g in RG[(RG[:,0]<=t)&(RG[:,0]+.20>t)]:
        u=(t-T)/.20;o.append((x,y,-r*(1+.20*u),g*(1-u)**1.5*min(1,r/40+.35),2.2+r*.05*(1+u)))
    return np.array(o if o else np.zeros((1,5)),'f4'),len(o)
def spr(t,z,h):
    im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),t,font=fo(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
head=spr(HEAD,70,100)
def put(o,a,y,sc=1.):
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,a.shape[0]/2*(1-sc)]]),(W,a.shape[0]))
    r=o[y:y+a.shape[0]].astype('f4');o[y:y+a.shape[0]]=(r+(np.array([66,26,62],'f4')-r)*a[...,None]).astype('u1')
def scene(i):
    o=np.empty((H,W,3),'u1');b=np.ascontiguousarray(B[off[i]:off[i+1]]);tip=M[i,4:9].copy()
    for k in range(5):
        t=M[i,9+k]
        if t>=0: tip[k]+=5*np.exp(-t*20)*np.sin(t*170)
    f,nf=fx(float(M[i,0]));L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(b),len(b),fp(tip),fp(f),nf);return o
def text(o,i):
    put(o,head,166);n=cn[i];j=i
    while j>0 and j>i-12 and cn[j-1]==cn[i]: j-=1
    if n not in _c: _c[n]=spr(str(n),150,170)
    put(o,_c[n],262,1+.09*np.exp(-(i-j)/4)*(i-12<j)*(j>0)*(M[i,2]<2));return o
def frame(i): return text(scene(i),i)

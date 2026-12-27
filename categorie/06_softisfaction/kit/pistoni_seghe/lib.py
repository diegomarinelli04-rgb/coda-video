import numpy as np, ctypes as ct, cv2
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:a.ctypes.data_as(ct.POINTER(F));up=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_uint8));ip=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_int))
M=np.fromfile('meta.bin','f4').reshape(-1,16);B=np.fromfile('balls.bin','f4').reshape(-1,8)
cn=M[:,2].astype(int);off=np.concatenate([[0],np.cumsum(cn)])
NF=len(M);T2=int(np.argmax(M[:,9]==2))
rng=np.random.default_rng(5)
# voronoi
s=[]
while len(s)<95:
    p=rng.uniform([20,400],[1060,1630])
    if all((p[0]-q[0])**2+(p[1]-q[1])**2>78**2 for q in s): s.append(p)
s=np.array(s,'f4')
yy,xx=np.mgrid[0:H,0:W].astype('f4');wx=xx+9*np.sin(yy*.021)+5*np.sin(yy*.063+xx*.02);wy=yy+9*np.sin(xx*.023)
best=np.full((H,W),1e12,'f4');sec=best.copy();lab=np.zeros((H,W),'u1')
for i,p in enumerate(s):
    d=np.sqrt((wx-p[0])**2+(wy-p[1])**2);m=d<best;sec=np.where(m,best,np.minimum(sec,d));best=np.where(m,d,best);lab[m]=i+1
edge=(np.clip(2.2-(sec-best)*.62,0,1)*255).astype('u1');del best,sec
L.set_maps(up(edge),up(lab));lab.setflags(write=False)
box=np.zeros((len(s),4),'i4');cen=s.copy()
for i in range(len(s)):
    ys,xs=np.where(lab==i+1);box[i]=[xs.min(),xs.max(),max(ys.min(),390),min(ys.max(),1640)]
vel=np.zeros((len(s),5),'f4')
for i,p in enumerate(cen):
    d=p-[540,1000];r=np.hypot(*d)+30;vel[i]=[d[0]/r*rng.uniform(500,1500),d[1]/r*rng.uniform(600,1900),rng.uniform(-900,1500),rng.uniform(-4,4),rng.uniform(.8,1.12)]
GF='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
fnt=lambda z,f=GF:ImageFont.truetype(f,z)
f1,f2,f3,f4=fnt(66),fnt(34),fnt(104),fnt(40)
INK=(62,26,58)
def spr(draw,h):
    im=Image.new('L',(W,h),0);draw(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
head=spr(lambda d:(d.text((540,45),"EVERY CUT MAKES TWO",font=f1,fill=255,anchor='mm')),90)
_c={}
def counter(n):
    if n not in _c:
        def dr(d):
            a=f"{n:,}";b="/ 1,000 = BOOM";wa=d.textlength(a,font=f3);wb=d.textlength(b,font=f4);x=540-(wa+18+wb)/2
            d.text((x,92),a,font=f3,fill=255,anchor='ls');d.text((x+wa+18,92),b,font=f4,fill=165,anchor='ls')
        _c.clear();_c[n]=spr(dr,120)
    return _c[n]
def put(img,a,y,col,scale=1):
    if scale!=1:
        h=a.shape[0];a=cv2.warpAffine(a,np.float32([[scale,0,540*(1-scale)],[0,scale,h*.6*(1-scale)]]),(W,h))
    r=img[y:y+a.shape[0]];r[:]=(r+(np.array(col,'f4')-r)*a[...,None]).astype('u1')
fill=np.clip((M[:,1]-1)/999,0,1)**.62
shk=np.random.default_rng(2).normal(size=(NF,2))
_prep=[False]
E0=None
def frame(i):
    o=np.empty((H,W,3),'u1');m=np.ascontiguousarray(M[i]);b=np.ascontiguousarray(B[off[i]:off[i+1]]) if cn[i] else np.zeros((1,8),'f4')
    ph=int(m[9]);n=int(m[1])
    fl=float(fill[max(0,i-3):i+1].mean())
    if ph<2:
        pulse=0.
        if ph==1: pulse=.5+.5*np.sin(m[10]*28)
        L.render(up(o),fp(b),int(cn[i]),fp(m),F(fl),F(pulse))
        if ph==1:
            u=m[10]/1.75;L.crack(up(o),F(u));a=9*u*u
            dx,dy=np.round(shk[i]*a*.6).astype(int);o=cv2.warpAffine(o,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        elif m[4:7].max()>0:
            # colpetto quando un pistone arriva in cima
            pass
    else:
        if not _prep[0]:
            L.prep(fp(np.ascontiguousarray(M[T2-1])),F(1.));_prep[0]=True
        e=float(m[10]);u=(i-T2)/60
        sh=np.zeros((len(s),8),'f4');k=1400/np.maximum(1400-vel[:,2]*e*1.0,40)
        X=cen[:,0]+vel[:,0]*e;Y=cen[:,1]+vel[:,1]*e+250*e*e
        sh[:,0:2]=cen;sh[:,2]=540+(X-540)*k;sh[:,3]=1000+(Y-1000)*k;sh[:,4]=k;sh[:,5]=vel[:,3]*e;sh[:,6]=(k<6);sh[:,7]=1+(vel[:,4]-1)*min(1,e*4)
        q=np.argsort(k)
        bl=np.zeros((3,4),'f4')
        for j,(x,y,r,vx,vy,vz) in enumerate([(540,850,120,260,-900,900),(60,1010,100,-700,-300,500),(1020,1010,100,800,350,700)]):
            kk=1400/max(1400-vz*e,60);bl[j]=[540+(x+vx*e-540)*kk,1000+(y+vy*e-1000)*kk,r*kk if kk<6 else 0,float(M[T2-1,0])*8+e*9]
        ring=min(1,u/.55) if u<.55 else 0
        flash=max(0,1-u/.16)*.85
        L.render_boom(up(o),fp(b),int(cn[i]),fp(np.ascontiguousarray(sh)),ip(np.ascontiguousarray(box)),len(s),fp(bl),F(flash),F(ring),F(e),F(float(m[11])))
        a=26*np.exp(-u*7)
        if a>.7:
            dx,dy=np.round(shk[i]*a).astype(int);o=cv2.warpAffine(o,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    put(o,head,168,INK)
    j=i
    while j>0 and j>i-14 and M[j,1]==M[i,1]: j-=1
    since=i-j
    pop=1+.10*np.exp(-since/4) if (n>1 and n<260 and ph==0) else 1
    if ph==1: pop=1.08+.05*np.sin(m[10]*28)
    if ph==2: 
        if m[11]>.55: n=1
    put(o,counter(n),262,(226,40,48) if (n>=1000) else INK,pop)
    return o

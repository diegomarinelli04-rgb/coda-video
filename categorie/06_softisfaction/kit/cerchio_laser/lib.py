import numpy as np, ctypes as ct, cv2
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:np.ascontiguousarray(a,'f4').ctypes.data_as(ct.POINTER(F));up=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_uint8))
M=np.fromfile('meta.bin','f4').reshape(-1,16);B=np.fromfile('balls.bin','f4').reshape(-1,10);cn=M[:,2].astype(int);off=np.r_[0,np.cumsum(cn)];NF=len(M);T2=int(np.argmax(M[:,9]==2));CX,CY,RR=540,1010,430
r_=np.random.default_rng(3);NA=54;aa=np.arange(NA)*2*np.pi/NA+.05;av=np.stack([r_.uniform(500,1700,NA),r_.uniform(-600,1500,NA),r_.uniform(-7,7,NA)],1)
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z)
def spr(fn,h):
    im=Image.new('L',(W,h),0);fn(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
head=spr(lambda d:d.text((540,45),"EVERY LASER CUT MAKES TWO",font=fo(56),fill=255,anchor='mm'),90);f3,f4=fo(108),fo(40);_c={}
def counter(n):
    if n not in _c:
        def dr(d):
            a=f"{n:,}";b="/ 2,000 = BOOM";wa=d.textlength(a,font=f3);wb=d.textlength(b,font=f4);x=540-(wa+18+wb)/2;d.text((x,96),a,font=f3,fill=255,anchor='ls');d.text((x+wa+18,96),b,font=f4,fill=150,anchor='ls')
        _c.clear();_c[n]=spr(dr,124)
    return _c[n]
def put(o,a,y,col,sc=1):
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,a.shape[0]*.6*(1-sc)]]),(W,a.shape[0]))
    r=o[y:y+a.shape[0]];s=np.roll(cv2.GaussianBlur(a,(0,0),6),4,0)[...,None]*.55;q=r*(1-s);r[:]=(q+(np.array(col,'f4')-q)*a[...,None]).astype('u1')
fill=np.clip((M[:,1]-1)/1999,0,1)**.7;shk=np.random.default_rng(2).normal(size=(NF,2))
def shift(o,d):
    dx,dy=np.round(d).astype(int);return cv2.warpAffine(o,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
def frame(i):
    o=np.empty((H,W,3),'u1');m=M[i];b=B[off[i]:off[i+1]] if cn[i] else np.zeros((1,10),'f4');ph=int(m[9]);n=int(m[1]);fl=float(fill[max(0,i-3):i+1].mean())
    if ph<2:
        pulse=0.
        if ph==1: u=m[10]/1.95;pulse=.10+.9*u**2*(.6+.4*np.sin(m[10]*34))
        L.render(up(o),fp(b),int(cn[i]),fp(m),F(fl),F(pulse))
        if ph==1: o=shift(o,shk[i]*7*u**3)
    else:
        e=float(m[10]);u=(i-T2)/60;k=1400/np.maximum(1400-av[:,1]*e,50);x=CX+np.cos(aa)*(RR+av[:,0]*e)*k;y=CY+np.sin(aa)*(RR+av[:,0]*e*1.15)*k
        arc=np.stack([x,y,aa+np.pi/2+av[:,2]*e,np.full(NA,2*np.pi*RR/NA*1.02)*k,np.clip(1.25-e*1.1,0,1)*(k<6),3.2*k],1)
        A=[-np.pi/2,np.pi/6,5*np.pi/6];sc=[]
        for j,(v,vz,w) in enumerate([(700,900,5.),(820,500,-6.),(760,1100,4.5)]):
            kk=1400/max(1400-vz*e,60);d=RR+v*e;sc.append([CX+np.cos(A[j])*d*kk,CY+np.sin(A[j])*d*kk,A[j]+np.pi+w*e,kk if kk<4.5 else 0,.5])
        ts=1. if u<.09 else .15+.95*np.exp(-(u-.09)*13) if u<1.5 else .15+1.5*np.clip((u-1.5)/.7,0,1)
        b=b.copy();b[:,8:10]*=min(1,ts+.12)
        L.boom(up(o),fp(b),int(cn[i]),fp(arc),NA,fp(np.array(sc)),F(max(0,1-u/.15)*.85),F(min(1,u/.55) if u<.55 else 0),F(float(m[11])),F(0 if u>.12 else 1-u/.12))
        a=26*np.exp(-u*7)
        if a>.7: o=shift(o,shk[i]*a)
    put(o,head,150,(255,255,255));j=i
    while j>0 and j>i-14 and M[j,1]==M[i,1]: j-=1
    pop=1+.10*np.exp(-(i-j)/4) if (1<n<400 and ph==0) else 1
    if ph==1: pop=1.07+.05*np.sin(m[10]*30)
    if ph==2 and m[11]>.55: n=1
    put(o,counter(n),236,(255,82,92) if n>=2000 else (255,255,255),pop);return o

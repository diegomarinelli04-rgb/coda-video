import numpy as np, ctypes as ct, cv2
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:np.ascontiguousarray(a,'f4').ctypes.data_as(ct.POINTER(F));up=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_uint8))
M=np.fromfile('meta.bin','f4').reshape(-1,16);B=np.fromfile('balls.bin','f4').reshape(-1,10);cn=M[:,2].astype(int);off=np.r_[0,np.cumsum(cn)];NF=len(M);T2=int(np.argmax(M[:,9]==2));CX,CY,RR=540,1010,430
r_=np.random.default_rng(3);NA=54;aa=np.arange(NA)*2*np.pi/NA+.05;av=np.stack([r_.uniform(500,1700,NA),r_.uniform(-600,1500,NA),r_.uniform(-7,7,NA)],1)
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z)
def spr(fn,h):
    im=Image.new('L',(W,h),0);fn(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
head=spr(lambda d:d.text((540,45),"EVERY SNIP MAKES TWO",font=fo(64),fill=255,anchor='mm'),90);f3,f4=fo(108),fo(40);_c={}
head0=spr(lambda d:d.text((540,45),"HOW DOES IT KEEP MISSING?",font=fo(60),fill=255,anchor='mm'),90);_m={}
def missed(k):
    if k not in _m:
        def dr(d):
            a=f"{k}";b="near misses" if k!=1 else "near miss";wa=d.textlength(a,font=f3);wb=d.textlength(b,font=f4);x=540-(wa+18+wb)/2;d.text((x,96),a,font=f3,fill=255,anchor='ls');d.text((x+wa+18,96),b,font=f4,fill=170,anchor='ls')
        _m[k]=spr(dr,124)
    return _m[k]
TC=int(np.argmax(M[:,1]>1))            # primo taglio
MI=[i for i in range(1,TC) if M[i,6]>M[i-1,6]];sp_=np.random.default_rng(5)
SK=[(i,M[i,8],M[i,12],sp_.uniform(0,2*np.pi,22),sp_.uniform(180,900,22),sp_.uniform(.18,.5,22)) for i in MI]
def sparks(o,i):
    for j,x,y,a,v,l in SK:
        t=(i-j)/60
        if not 0<=t<.5: continue
        for q in range(len(a)):
            if t>l[q]: continue
            k=1-t/l[q];d=v[q]*(1-np.exp(-5*t))/5;e=v[q]*(1-np.exp(-5*(t+.022)))/5;c,s=np.cos(a[q]),np.sin(a[q]);P=lambda r:(int((x+c*r)*16),int((y+s*r+300*t*t)*16));cv2.line(o,P(d),P(e),(255,int(150+90*k),int(60+120*k*k)),1+int(2.4*k),cv2.LINE_AA,4)
def zoom(o,m):
    k=float(m[7])
    if k<.01: return o
    z=1+.17*k*k*(3-2*k);x,y=float(m[8]),410.;return cv2.warpAffine(o,np.float32([[z,0,x*(1-z)],[0,z,y*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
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
def scene(i):
    o=np.empty((H,W,3),'u1');m=M[i];b=B[off[i]:off[i+1]] if cn[i] else np.zeros((1,10),'f4');ph=int(m[9]);fl=float(fill[max(0,i-3):i+1].mean())
    if ph<2:
        pulse=0.;u=0
        if ph==1: u=m[10]/1.5;pulse=.15+.85*u*(.6+.4*np.sin(m[10]*34))
        m=m.copy();m[11]=0;L.render(up(o),fp(b),int(cn[i]),fp(m),F(fl),F(pulse))
        if i<TC+40: sparks(o,i)
        o=zoom(o,m)
        if ph==1: o=shift(o,shk[i]*8*u*u)
        if TC<=i<TC+16: o=shift(o,shk[i]*5*np.exp(-(i-TC)/5))
        return o
    e=float(m[10]);u=(i-T2)/60;h=float(m[11]);k=1400/np.maximum(1400-av[:,1]*e,50);x=CX+np.cos(aa)*(RR+av[:,0]*e)*k;y=CY+np.sin(aa)*(RR+av[:,0]*e*1.15)*k
    arc=np.stack([x,y,aa+np.pi/2+av[:,2]*e,np.full(NA,2*np.pi*RR/NA*1.02)*k,np.clip(1.25-e*1.1,0,1)*(k<6),3.2*k],1)
    A=[-np.pi/2,np.pi/6,5*np.pi/6];sc=[]
    for j,(v,vz,w) in enumerate([(700,900,5.),(820,500,-6.),(760,1100,4.5)]):
        kk=1400/max(1400-vz*e,60);d=RR+v*e;sc.append([CX+np.cos(A[j])*d*kk,CY+np.sin(A[j])*d*kk,A[j]+np.pi+w*e,kk if kk<4.5 else 0,.52])
    if h>0:                              # la pallina che si riforma, con un colpetto elastico alla fine
        q=min(1,h/.88);r=62*q**1.6*(1+.13*np.sin(np.clip((h-.86)/.14,0,1)*np.pi));me=np.array([[CX,CY,r,0,99,1,0,0,0,0]],'f4');b=b[::max(1,int(1+14*np.clip((h-.55)/.3,0,1)))] if h<.87 else b[:0];b=np.r_[b,me].astype('f4') if r>3 else b
    dim=max(0,1-u/.12) if h==0 else np.clip((h-.72)/.28,0,1)**2
    L.boom(up(o),fp(b),len(b),fp(arc),NA,fp(np.array(sc)),F(max(0,1-u/.15)*.85),F(min(1,u/.55) if u<.55 else 0),F(0),F(dim))
    a=26*np.exp(-u*7)
    return shift(o,shk[i]*a) if a>.7 else o
F0=None
def text(o,i):
    m=M[i];n=int(m[1]);ph=int(m[9])
    if i<TC:
        put(o,head0,150,(255,255,255));k=int(m[6])
        if k: j=[q for q in MI if q<=i][-1];put(o,missed(k),236,(255,205,96),1+.22*np.exp(-(i-j)/5))
        return o
    put(o,head,150,(255,255,255),1+.18*np.exp(-(i-TC)/5) if i<TC+30 else 1);j=i
    while j>0 and j>i-14 and M[j,1]==M[i,1]: j-=1
    pop=1+.10*np.exp(-(i-j)/4) if (1<n<400 and ph==0) else 1
    if ph==1: pop=1.07+.05*np.sin(m[10]*30)
    if ph==2 and m[11]>0: n=max(1,int(2000*(1-m[11])**1.7))
    put(o,counter(n),236,(255,82,92) if n>=2000 else (255,255,255),pop);return o
def frame(i):
    global F0
    o=text(scene(i),i);r=NF-1-i
    if r<9:
        if F0 is None: F0=text(scene(0),0)
        o=cv2.addWeighted(o,(r+1)/10,F0,1-(r+1)/10,0)
    return o

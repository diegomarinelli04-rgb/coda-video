import numpy as np,ctypes as ct,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:np.ascontiguousarray(a,'f4').ctypes.data_as(ct.POINTER(F));NC=14
M=np.fromfile('meta.bin','f4').reshape(-1,12);N1=len(M);B=np.fromfile('balls.bin','f4').reshape(-1,NC);cn=M[:,1].astype(int);off=np.r_[0,np.cumsum(cn)]
ZO=78;NF=N1+ZO                          # alla fine la camera entra nella biglia d'oro: dentro c'e' il primo fotogramma
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z);_c={};HEAD='WILL IT CATCH THE GOLD ONE?'
def spr(t,z,h):
    im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),t,font=fo(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
head=spr(HEAD,56,90)
def put(o,a,y,sc=1.,al=1.):
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,a.shape[0]/2*(1-sc)]]),(W,a.shape[0]))
    r=o[y:y+a.shape[0]].astype('f4');s=np.roll(cv2.GaussianBlur(a,(0,0),5),4,0)[...,None]*.45*al;r*=1-s;o[y:y+a.shape[0]]=(r+(np.array([255,248,232],'f4')-r)*(a*al)[...,None]).astype('u1')
def vib(i):
    v=np.zeros(3,'f4')
    for k in range(3):
        s,t=M[i,5+k],M[i,8+k]
        if s==1 and t<.09: v[k]=1.6*np.sin(t*210)
        if s==2: v[k]=3.2*np.exp(-t*16)*np.sin(t*230)
    return v
def scene(i):
    o=np.empty((H,W,3),'u1');b=np.ascontiguousarray(B[off[i]:off[i+1]]);L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(b),len(b),fp(M[i]),fp(vib(i)))
    d=0.
    for k in range(3):
        if M[i,5+k]==2: d+=4.0*np.exp(-M[i,8+k]*20)*np.cos(M[i,8+k]*150)
    if abs(d)>.4: o=cv2.warpAffine(o,np.float32([[1,0,0],[0,1,d]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o
def text(o,i):
    put(o,head,118);n=cn[i];j=i
    while j>0 and j>i-12 and cn[j-1]==cn[i]: j-=1
    if n not in _c: _c[n]=spr(str(n),112,120)
    put(o,_c[n],196,1+.09*np.exp(-(i-j)/4)*(i-12<j)*(j>0));return o
_z={}
def zoom(i):
    """entra nella biglia d'oro; al centro, rifratto, compare il primo fotogramma che poi riempie lo schermo"""
    if not _z:
        a=text(scene(N1-1),N1-1);b=text(scene(0),0);g=B[off[N1-1]:off[N1]];g=g[g[:,11]>0][0];_z.update(a=a.astype('f4'),b=b.astype('f4'),x=float(g[0]),y=float(g[1]),R=float(g[2]))
    u=(i-N1+1)/ZO;e=u*u*(3-2*u)*.35+.65*u**2.2;R0=_z['R'];RE=1290.;Z=(RE/R0)**e;m=1-(1-min(1,u/.8))**2.2;cx=_z['x']+(540-_z['x'])*m;cy=_z['y']+(960-_z['y'])*m
    yy,xx=np.mgrid[0:H,0:W].astype('f4');dx=xx-cx;dy=yy-cy;r=np.hypot(dx,dy);R=R0*Z
    bg=cv2.remap(_z['a'],_z['x']+dx/Z,_z['y']+dy/Z,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if Z>1.6:
        s=min(9,(Z-1.6)*2.2);bg=cv2.GaussianBlur(bg,(0,0),s)
    q=np.clip(r/R,0,1);S=R/RE;k=1-S;ben=1+k*.75*q**3+k*.05   # lente: piu' forte al bordo, svanisce arrivando
    sx=540+dx/S*ben;sy=960+dy/S*ben;src=_z['b'] if S>=.5 else cv2.GaussianBlur(_z['b'],(0,0),.42/S)
    w=cv2.remap(src,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);fu=np.maximum(np.maximum(-sx,sx-W+1),np.maximum(-sy,sy-H+1));fu=np.clip(fu/160,0,1)[...,None]   # oltre i bordi: solo muro
    w=w*(1-fu)+np.array([46,102,94],'f4')*fu
    a=np.clip((u-.24)/.36,0,1);a=a*a*(3-2*a);ins=np.clip(R-r+.5,0,1);g=1-S**1.5;ri=np.clip((q-.66)/.34,0,1)**2*g        # al bordo resta il vetro d'oro
    lo=np.clip((dx*.6+dy*.8)/R,0,1)*np.clip((q-.55)/.4,0,1)*g;w=w*(1-.70*ri[...,None])+np.array([255,186,70],'f4')*(.42*ri+.30*lo)[...,None]
    hu=((dx/R+.36)*.8-(dy/R+.44)*.6);hv=((dx/R+.36)*.6+(dy/R+.44)*.8);wn=np.clip((.105-abs(hu))/.02,0,1)*np.clip((.07-abs(hv))/.02,0,1)*np.clip((abs(hu)-.004)/.006,.25,1)*np.clip((1-S)*2.2-.35,0,1);w=w+(np.array([255,252,244],'f4')-w)*(.80*wn)[...,None]
    al=(a*ins)[...,None];return np.clip(bg*(1-al)+w*al+.5,0,255).astype('u1')
def frame(i): return text(scene(i),i) if i<N1 else zoom(i)

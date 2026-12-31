import numpy as np,ctypes as ct,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:np.ascontiguousarray(a,'f4').ctypes.data_as(ct.POINTER(F));NC=9
M=np.fromfile('meta.bin','f4').reshape(-1,12);NF=len(M);B=np.fromfile('balls.bin','f4').reshape(-1,NC);cn=M[:,1].astype(int);off=np.r_[0,np.cumsum(cn)]
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z);_c={};HEAD='HOW MANY DROPS IN ONE BALL?'
def spr(t,z,h):
    im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),t,font=fo(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
head=spr(HEAD,55,90)
def put(o,a,y,sc=1.):
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,a.shape[0]/2*(1-sc)]]),(W,a.shape[0]))
    r=o[y:y+a.shape[0]].astype('f4');o[y:y+a.shape[0]]=(r+(np.array([24,44,62],'f4')-r)*a[...,None]).astype('u1')
def scene(i):
    o=np.empty((H,W,3),'u1');b=np.ascontiguousarray(B[off[i]:off[i+1]]);L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(b),len(b),fp(M[i,2:4]));d=0.
    for h in(0,1):
        if M[i,6+h]==2: d+=3.0*np.exp(-M[i,8+h]*22)*np.cos(M[i,8+h]*150)*(1 if h==0 else -1)
    if abs(d)>.4: o=cv2.warpAffine(o,np.float32([[1,0,0],[0,1,d]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o
def text(o,i):
    put(o,head,170);n=cn[i];j=i
    while j>0 and j>i-12 and cn[j-1]==cn[i]: j-=1
    if n not in _c: _c[n]=spr(str(n),150,170)
    put(o,_c[n],252,1+.09*np.exp(-(i-j)/4)*(i-12<j)*(j>0)*(M[i,4]==0));return o
def frame(i): return text(scene(i),i)

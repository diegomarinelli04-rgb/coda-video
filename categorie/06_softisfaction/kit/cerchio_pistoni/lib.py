import numpy as np,ctypes as ct,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:a.ctypes.data_as(ct.POINTER(F))
M=np.fromfile('meta.bin','f4').reshape(-1,12);NF=len(M);cn=M[:,1].astype(int);sz=np.fromfile('balls.bin','f4').reshape(-1,8)
# nella fusione ogni fotogramma ha N0+1 palline
FU=int(np.argmax(M[:,4]>0));N0=cn[FU-1];cnt=np.where(np.arange(NF)>=FU,N0+1,cn);off=np.r_[0,np.cumsum(cnt)];assert off[-1]==len(sz),(off[-1],len(sz))
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z);_c={}
HEAD='HOW MANY BEFORE THEY JAM?';SHOW=M[:,1].astype(int);SHOW=np.where(M[:,4]>0,np.maximum(1,M[:,6]).astype(int),SHOW)
def spr(t,z,h):
    im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),t,font=fo(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
head=spr(HEAD,60,100)
def put(o,a,y,sc=1.,al=1.):
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,a.shape[0]/2*(1-sc)]]),(W,a.shape[0]))
    r=o[y:y+a.shape[0]].astype('f4');o[y:y+a.shape[0]]=(r+(np.array([38,36,46],'f4')-r)*(a*al)[...,None]).astype('u1')
rng=np.random.default_rng(4);SK=rng.normal(size=(NF,4)).astype('f4')
def scene(i):
    o=np.empty((H,W,3),'u1');b=np.ascontiguousarray(sz[off[i]:off[i+1]]);m=M[i];D=np.array(m[2:4],'f4');sk=np.zeros(4,'f4')
    for a in(0,1): sk[a*2]=SK[i,a*2]*1.1*np.clip((m[7+a]-28)/60,0,1)*(m[9+a]==1)
    L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(b),len(b),fp(D),fp(sk));return o
def text(o,i):
    put(o,head,170);n=int(SHOW[i]);j=i
    while j>0 and j>i-12 and SHOW[j-1]==SHOW[i]: j-=1
    k=str(n)
    if k not in _c: _c[k]=spr(k,150,190)
    put(o,_c[k],258,1+.09*np.exp(-(i-j)/4)*(j>i-12));return o
def frame(i): return text(scene(i),i)

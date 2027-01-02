import numpy as np,ctypes as ct,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:np.ascontiguousarray(a,'f4').ctypes.data_as(ct.POINTER(F));NC=11
M=np.fromfile('meta.bin','f4').reshape(-1,16);NF=len(M);B=np.fromfile('balls.bin','f4').reshape(-1,NC);BD=np.fromfile('band.bin','f4').reshape(-1,241,2);off=np.r_[0,np.cumsum(M[:,2].astype(int))];SHOW=M[:,1].astype(int)
E=np.fromfile('ev.bin','f4').reshape(-1,5);T9=float(E[E[:,1]==9][0,0]);T10=float(E[E[:,1]==10][0,0])
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z);_c={};HEAD='HOW MANY BEFORE IT SNAPS?'
def spr(t,z,h):
    im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),t,font=fo(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
head=spr(HEAD,62,100);from scipy.ndimage import gaussian_filter1d as gf;[BD.__setitem__(i,gf(BD[i],3.5,axis=0,mode='nearest')) for i in np.where(M[:,3]==1)[0]]
sk=np.random.default_rng(3).normal(size=(NF,2))
def put(o,a,y,sc=1.):
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,a.shape[0]/2*(1-sc)]]),(W,a.shape[0]))
    r=o[y:y+a.shape[0]].astype('f4');o[y:y+a.shape[0]]=(r+(np.array([128,14,50],'f4')-r)*a[...,None]).astype('u1')
def scene(i):
    o=np.empty((H,W,3),'u1');b=np.ascontiguousarray(B[off[i]:off[i+1]]) if off[i+1]>off[i] else np.zeros((1,NC),'f4');m=M[i]
    L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(b),len(b),fp(m[8:12]),fp(BD[i]),int(m[3]),F(max(1.,float(m[4]))))
    t=float(m[0]);d=np.zeros(2)
    if m[5]==1: d=sk[i]*1.7*min(1,m[6]/1.1)**2
    if m[5]>=2:
        a=15*np.exp(-(t-T9)*7);d=np.array([np.sin((t-T9)*95),np.cos((t-T9)*83)])*a
        if t>=T10: d=d+np.array([0,4*np.exp(-(t-T10)*18)*np.cos((t-T10)*120)])
    if abs(d).max()>.3: o=cv2.warpAffine(o,np.float32([[1,0,d[0]],[0,1,d[1]]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o
def text(o,i):
    put(o,head,166);n=SHOW[i];j=i
    while j>0 and j>i-12 and SHOW[j-1]==SHOW[i]: j-=1
    if n not in _c: _c[n]=spr(str(n),150,170)
    put(o,_c[n],258,1+.09*np.exp(-(i-j)/4)*(i-12<j)*(j>0)*(M[i,5]==0));return o
def frame(i): return text(scene(i),i)

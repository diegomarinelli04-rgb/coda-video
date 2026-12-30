import numpy as np,ctypes as ct,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;L=ct.CDLL('./render.so');F=ct.c_float;fp=lambda a:a.ctypes.data_as(ct.POINTER(F))
M=np.fromfile('meta.bin','f4').reshape(-1,12);NF=len(M);cn=M[:,1].astype(int);sz=np.fromfile('balls.bin','f4').reshape(-1,8)
# nella fusione ogni fotogramma ha N0+1 palline
FU=int(np.argmax(M[:,4]>0));N0=cn[FU-1];cnt=np.where(np.arange(NF)>=FU,N0+1,cn);off=np.r_[0,np.cumsum(cnt)];assert off[-1]==len(sz),(off[-1],len(sz))
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';fo=lambda z:ImageFont.truetype(P,z);_c={}
HEAD='HOW MANY BY MIDNIGHT?';SHOW=M[:,1].astype(int);SHOW=np.where(M[:,4]>0,np.maximum(1,M[:,6]).astype(int),SHOW)
def spr(t,z,h):
    im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),t,font=fo(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
head=spr(HEAD,60,100)
def put(o,a,y,sc=1.,al=1.):
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,a.shape[0]/2*(1-sc)]]),(W,a.shape[0]))
    r=o[y:y+a.shape[0]].astype('f4');o[y:y+a.shape[0]]=(r+(np.array([255,244,222],'f4')-r)*(a*al)[...,None]).astype('u1')
def dial():
    S=2;im=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(im);cx,cy=540*S,1030*S
    f=ImageFont.truetype(SER,86*S)
    for k in range(60):
        a=np.radians(k*6);r0,r1,w=(424,444,7) if k%5==0 else (434,444,2.6);u=np.array([np.sin(a),-np.cos(a)]);t=np.array([u[1],-u[0]])*w/2
        d.polygon([tuple((np.array([540,1030])+u*r+s*t)*S) for r,s in((r0,-1),(r1,-1),(r1,1),(r0,1))],fill=235)
    d.ellipse([(540-449)*S,(1030-449)*S,(540+449)*S,(1030+449)*S],outline=200,width=2*S)
    for k,n in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
        g=Image.new('L',(300*S,140*S),0);ImageDraw.Draw(g).text((150*S,70*S),n,font=f,fill=240,anchor='mm');g=g.resize((int(300*S*.86),140*S)).rotate(-k*30+(180 if 3<k<9 else 0),expand=True,resample=Image.BICUBIC)
        a=np.radians(k*30);x,y=(540+np.sin(a)*366)*S,(1030-np.cos(a)*366)*S;im.paste(255,(int(x-g.width/2),int(y-g.height/2)),g)
    return np.ascontiguousarray(np.asarray(im.resize((W,H),Image.LANCZOS)),'f4')/255
import glob
SER=[p for p in glob.glob('/usr/share/fonts/truetype/google-fonts/*') if 'PlayfairDisplay' in p and 'Italic' not in p]
SER=(sorted(SER,key=lambda p:('Bold' not in p,p))+['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'])[0]
INK=np.ascontiguousarray(dial(),'f4');L.setink(fp(INK))
def scene(i):
    o=np.empty((H,W,3),'u1');b=np.ascontiguousarray(sz[off[i]:off[i+1]]);m=M[i];D=np.array(m[2:4],'f4');sk=np.array([m[7],m[8],m[9],0],'f4')
    L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(b),len(b),fp(D),fp(sk));return o
def text(o,i):
    put(o,head,175);n=int(SHOW[i]);j=i
    while j>0 and j>i-12 and SHOW[j-1]==SHOW[i]: j-=1
    k=f'{n:,}'
    if k not in _c: _c[k]=spr(k,150,190)
    put(o,_c[k],262,1+.09*np.exp(-(i-j)/4)*(j>i-12));return o
def frame(i): return text(scene(i),i)

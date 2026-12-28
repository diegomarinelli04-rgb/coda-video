import numpy as np,ctypes as ct,cv2,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;CELL=.005;GX,GY=1100,2128;WID=5.0;TILT=np.radians(21);LAY=-.030;DARK=bool(int(os.environ.get('DARK','1')))
TOP=(.80,.755,.69) if not DARK else (.026,.025,.030)
def compile_(): 
    open('cfg.h','w').write(f"#define W {W}\n#define H {H}\n#define CELL {CELL}f\n#define GX {GX}\n#define GY {GY}\n#define WID {WID}f\n#define TILT {TILT:.5f}f\n#define LAY {LAY}f\n#define TOPC v3({TOP[0]}f,{TOP[1]}f,{TOP[2]}f)\n#define GLIT {2.2 if DARK else 1.0}f\n#define EXPO {.62 if not DARK else .95}f\n")
    subprocess.run("gcc -O3 -march=native -ffast-math -shared -fPIC s.c -o s.so -lm",shell=True,check=True,stderr=subprocess.DEVNULL)
fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));c=lambda a:np.ascontiguousarray(a.astype('f4'));sm=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
# ---- strada della sfera: spirale di petali che cresce
R=.165;DEP=.064;SP=.322;NP=8;TURN=6.53;OY=.12;EL=1.30
th=np.linspace(0,2*np.pi*TURN,60000);b=SP*th/(2*np.pi);m=.14*sm((b-.15)/.9);r=b*(1+m*np.cos(NP*th+1.5*b));x=r*np.cos(th+np.pi/2);y=r*np.sin(th+np.pi/2)*(1+(EL-1)*sm(b/1.6))
# uscita: prosegue dritta verso il bordo
d=np.array([x[-1]-x[-40],y[-1]-y[-40]]);d/=np.linalg.norm(d);k=np.linspace(0,1,4000)[1:,None];p1=np.array([x[-1],y[-1]]);out=np.array([3.3,p1[1]-.25])
q1=p1+d*1.3;cv=(1-k)**2*p1+2*k*(1-k)*q1+k*k*out;PX=np.r_[x,cv[:,0]];PY=np.r_[y,cv[:,1]]+OY;S=np.r_[0,np.cumsum(np.hypot(np.diff(PX),np.diff(PY)))];SEND=S[-1];SPIR=S[len(x)-1]
T0=.30;T1=.62;V=2.95;ACC=1.1     # tocca la sabbia, parte, velocita, accelerazione
def arc(t):
    u=t-T1
    if u<=0: return 0.
    return V*(u*u/(2*ACC) if u<ACC else u-ACC/2)
TS=T1+ACC/2+SPIR/V;TX=T1+ACC/2+SEND/V;TR0=TX+.95;TR1=TR0+2.7;END=TR1+.05;NF=int(round(END*60));END=NF/60
def pos(t):
    s=arc(t)
    if s>=SEND: return None
    return np.interp(s,S,PX),np.interp(s,S,PY)
def bz(t):
    if t<T0: return R-DEP*1.15+4.2*(T0-t)+4.*(T0-t)**2
    return R-DEP*(1.15-.15*sm((t-T1)/.6))
def rakey(t): return 5.1-10.6*(t-TR0)/(TR1-TR0) if t>TR0 else 99.
def sun(t):   # il sole si sposta piano; giro veloce quando il disegno e' finito
    a=2*np.pi*t/END;az=np.radians(142+14*np.sin(a)+ -62*(sm((t-TS+.4)/1.2)-sm((t-TR0-.1)/1.6)));el=np.radians(27+2.5*np.cos(a));return np.array([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],'f4')
Lib=None;K=[]
def setup():
    global Lib
    Lib=ct.CDLL('./s.so');g=np.random.default_rng(5);n=lambda s:cv2.GaussianBlur(g.normal(size=(GY,GX)).astype('f4'),(0,0),s)
    n1=n(.75);n1=np.argsort(np.argsort(n1.ravel()[::1])).reshape(GY,GX)/(GX*GY) if 0 else (lambda a:np.clip(.5+a/a.std()*.24,0,1))(n1);n2=n(.8);n2/=n2.std();n3=n(.8);n3/=n3.std();n4=g.random((GY,GX))
    X=(np.arange(GX)-GX/2)*CELL;Y=(np.arange(GY)-GY/2)*CELL;XX,YY=np.meshgrid(X,Y);w=n(60);w/=w.std();w2=n(9);w2/=w2.std()
    u=(XX+.012*w+.003*w2)/.30;f=u-np.floor(u);tri=np.minimum(f,1-f)*2;hr=.034*(sm(tri*1.15)-.62)+.0012*w2+.0010*n(3)/n(3).std()
    PAL=np.array([[.86,.018,.05],[.95,.16,.012],[.98,.50,.015],[.32,.62,.03],[.01,.50,.42],[.012,.20,.80],[.20,.05,.70],[.72,.03,.42],[.86,.018,.05]]);yy=(YY-OY);rr=np.hypot(XX,yy/(1+(EL-1)*sm(np.hypot(XX,yy)/2.0)))/(SP*TURN*1.02);p=np.clip(rr*7.0,0,7.4);i=np.clip(p.astype(int),0,7);q=sm(p-i)[...,None];col=PAL[i]*(1-q)+PAL[i+1]*q
    A=[c(a) for a in(hr,n1,n2,n3,n4,col)];K.extend(A);Lib.setup(*[fp(a) for a in A])
rg=np.random.default_rng(9);NS=420;an=rg.uniform(0,2*np.pi,NS);ve=rg.uniform(.5,2.0,NS)*rg.uniform(.5,1,NS);up=rg.uniform(1.,4.2,NS)*rg.uniform(.5,1,NS);sz=rg.uniform(.006,.013,NS);sc=(rg.random(NS)<.6)*1.
def step(i):   # avanza la sabbia dal fotogramma i al successivo
    for k in range(6):
        t=(i+(k+1)/6)/60;p=pos(t)
        if t>=T0-.004 and p is not None and abs(p[0])<2.95:
            q=pos(t-.004) or p;v=np.array([p[0]-q[0],p[1]-q[1]]);l=np.hypot(*v);v=v/l if l>1e-5 else v*0
            if l>1e-5 or t<T0+.12: Lib.ball(*[ct.c_float(float(a)) for a in(p[0],p[1],bz(t),R,v[0],v[1])],5)
    a,b_=rakey(i/60),rakey((i+1)/60)
    if b_<50: Lib.rake(ct.c_float(float(min(a,6.)+.05)),ct.c_float(float(b_)))
F='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def layer(rows):
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m)
    for y,s,t in rows: d.text((W/2,y),t,font=ImageFont.truetype(F%'Bold',s),fill=255,anchor='mm')
    a=np.array(m).astype('f4')/255;return a[...,None],cv2.GaussianBlur(a,(0,0),9)[...,None]
TXT=layer([(165,70,'What’s hiding'),(247,70,'under the sand?')])
def paint(o,a,k):
    if k<=0: return o
    m,s=a;S_=o[60:340].astype('f4');q=m[60:340]*k;S_=S_*(1-.30*np.clip(s[60:340]*1.5,0,1)*k) if DARK else S_;o[60:340]=(S_*(1-q)+np.array([52,38,28] if not DARK else [255,248,238],'f4')*q).clip(0,255).astype('u1');return o
def draw(i):
    t=i/60;p=pos(t);b=np.array([p[0],p[1],bz(t),R] if p is not None and abs(p[0])<3.1 else [0,0,-9,-1],'f4');u=t-T0;sp=np.zeros((NS,5),'f4')
    if 0<u<1.0: h=up*u-4.9*u*u;sp=c(np.stack([np.cos(an)*(.12+ve*u),np.sin(an)*(.12+ve*u)+OY,np.maximum(h,0)+.02,np.where(h>0,sz,0),sc],1))
    o=np.empty((H,W,3),'u1');Lib.frame(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(c(sun(t))),fp(c(b)),ct.c_float(float(rakey(t))),fp(sp),NS)
    return paint(o,TXT,max(1-sm((t-3.0)/.5),sm((t-TR0-1.0)/.8)))
if __name__=='__main__': compile_();print(NF,END,TS,TX,TR0,SPIR)

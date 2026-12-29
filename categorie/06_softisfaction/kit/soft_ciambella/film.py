from lib8 import *
from PIL import Image,ImageDraw,ImageFont
SRC=[None]+[load(f) for f in ('b25.bin','b50.bin','b75.bin','b100.bin')]
YC=float(np.load('yc.npy'));TI=.40+np.sqrt(2*(Y0-YC)/16)
def rigid():
    y,v=Y0,0.;o=[];ev=[];dt=1/2400
    for k in range(int(6*2400)):
        if k%40==0:o.append(y)
        t=k*dt
        if t<.4: continue
        v-=16*dt;y+=v*dt
        if y<YC and v<0:
            if -v>.4: ev.append((t,-v));v=-v*.40
            else: v=0
            y=YC
    return np.array(o),ev
RG,REV=rigid()
OFF=0.;SPD=[(1.,1.),(.40,.62),(.40,.60),(.48,.68),(.24,.45)];LEN=[3.3,4.0,4.4,5.4,5.8]
def tmap(r,t):
    tt=OFF+t
    if tt<=TI: return tt
    a,b=SPD[r];u=tt-TI;k=[1,1.3,1.4,1.6,2.0][r];return TI+(a*u+(b-a)*(u*u/(2*k) if u<k else u-k/2))
ENT=.42
def mesh(r,t):
    st=tmap(r,t);d=2.4*(1-t/ENT)**3 if t<ENT else 0.
    if r==0:
        f=min(st*60,len(RG)-1.01);i=int(f);y=RG[i]*(1-f+i)+RG[i+1]*(f-i)+d;u=st-TI
        # tintinna sul cono: oscilla e si assesta come una moneta
        w=.085*np.exp(-2.6*u)*min(1,u/.05) if u>0 else 0;ph=26*u+9*u*u
        return torus(y+w*.32,w*np.cos(ph),w*np.sin(ph))
    if st<TI-.02: return torus(Y0+d-(8*(st-.4)**2 if st>.4 else 0))
    A=SRC[r];f=min(st*60,len(A)-1.01);i=int(f);w=f-i;return surf(dec(A[i])*(1-w)+dec(A[i+1])*w)
TAB=[(r,k/60) for r in range(5) for k in range(int(LEN[r]*60))];N=len(TAB);ST=[sum(int(x*60) for x in LEN[:r]) for r in range(6)];XF=24
FN=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',z)
def lay(s,z,h):
    im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),s,font=FN(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
NUM=[lay(f"{p}% SOFT",128,220) for p in (0,25,50,75,100)]
def put(o,a,y,sc=1.):
    h=a.shape[0]
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,h/2*(1-sc)]]),(W,h))
    s=np.roll(cv2.GaussianBlur(a,(0,0),9),7,0)*.55;r=o[y:y+h].astype('f4');r*=(1-s)[...,None]+s[...,None]*.12;r+=(255-r)*a[...,None];o[y:y+h]=r.astype('u1')
def frame(i):
    r,t=TAB[i];o=render(mesh(r,t));k=i-ST[r]
    if k<XF:
        q=(r-1)%5;p=render(mesh(q,LEN[q]+k/60));w=(k+1)/(XF+1);w=w*w*(3-2*w);o=cv2.addWeighted(o,w,p,1-w,0)
    put(o,NUM[r],95,1+.24*np.exp(-k/5)*np.cos(k/3.2));return o

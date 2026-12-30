import sys
from lib9 import *
from PIL import Image,ImageDraw,ImageFont
COL=[hx(c) for c in('2B6BFF','10B4CC','1FC47C','FFA21A','FF4776')];MILK=[.30,.34,.36,.40,.46];LV=[0,25,50,75,100]
SIM=[None]+[load(f'b{q}.bin') for q in(25,50,75,100)];TOP=YF+2*HB[1]+RS;Y0=4.72;G=16.;TI=float(np.sqrt(2*(Y0-TOP)/G))   # istante del contatto (tempo fisico)
def rigid():
    y,v=Y0,0.;o=[];ev=[];dt=1/2400
    for k in range(int(5*2400)):
        if k%20==0: o.append(y)
        v-=G*dt;y+=v*dt
        if y<TOP and v<0:
            if -v>.35: ev.append((k*dt,-v));v*=-.56
            else: v=0
            y=TOP
    return np.array(o),ev
RG,REV=rigid()
LEN=[3.2,4.4,4.7,4.6,5.4];ENT=.50;PRE=.62;SPD=[(.62,.66),(.42,.62),(.40,.62),(.40,.62),(.34,.412)]   # rallentatore: prima del contatto, subito dopo, poi
def tmap(r,t):
    if t<=ENT: return 0.
    u=t-ENT;t1=TI/PRE
    if u<=t1: return u*PRE
    a,b=SPD[r];u-=t1;k=1.4;return TI+(a*u+(b-a)*(u*u/(2*k) if u<k else u-k/2))
def ent(t): u=np.clip(t/ENT,0,1);return 1.5*(1-u)**2*(1+0*u)
VR0=soft(VR)
def state(r,t):
    s=tmap(r,t);d=ent(t)
    if r==0: f=min(s*120,len(RG)-1.01);i=int(f);return VR0,(.05,RG[i]*(1-f+i)+RG[i+1]*(f-i)+d,.04,RS)
    A,k=SIM[r];f=min(s*120,len(A)-1.01);i=int(f);w=f-i;b=k[i,:3]*(1-w)+k[i+1,:3]*w;p=dec(A[i])*(1-w)+dec(A[i+1])*w
    if r==4: m=surf(p,n0=N0) if s>TI-.02 else VR0
    else: m=soft(p)
    return m,(b[0],b[1]+d,b[2],RS)
TAB=[(r,k/60) for r in range(5) for k in range(int(LEN[r]*60))];N=len(TAB);ST=[sum(int(x*60) for x in LEN[:r]) for r in range(6)];XF=26
FN=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',z)
def lay(s,z,h): im=Image.new('L',(W,h),0);ImageDraw.Draw(im).text((540,h//2),s,font=FN(z),fill=255,anchor='mm');return np.asarray(im).astype('f4')/255
NUM=[lay(f"{p}% SOFT",132,220) for p in LV];INK=np.array([46,38,44],'f4')
def put(o,a,y,sc=1.,al=1.):
    h=a.shape[0]
    if sc!=1: a=cv2.warpAffine(a,np.float32([[sc,0,540*(1-sc)],[0,sc,h/2*(1-sc)]]),(W,h))
    r=o[y:y+h].astype('f4');o[y:y+h]=(r+(INK-r)*(a*al)[...,None]).astype('u1')
def scene(r,t): m,b=state(r,t);return render(m,COL[r],b,MILK[r])
def frame(i):
    r,t=TAB[i];o=scene(r,t);k=i-ST[r]
    if k<XF: q=(r-1)%5;p=scene(q,LEN[q]+k/60);w=(k+1)/(XF+1);w=w*w*(3-2*w);o=cv2.addWeighted(o,w,p,1-w,0)
    put(o,NUM[r],82,1+.20*np.exp(-k/5)*np.cos(k/3.2));return o
if __name__=='__main__':
    setup();import time;z=time.time();I=[frame(int(a)) for a in sys.argv[2:]];print(N,N/60,ST,(time.time()-z)/len(I));cv2.imwrite(sys.argv[1],cv2.resize(np.hstack(I),None,fx=.37,fy=.37,interpolation=cv2.INTER_AREA)[...,::-1],[1,93])

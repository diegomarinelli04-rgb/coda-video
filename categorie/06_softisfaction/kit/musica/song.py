"""spartito -> urti e pista. Inno alla gioia (Beethoven, pubblico dominio)"""
import numpy as np,colorsys
from track import *
Q=.5;G=20.;R0=.135;HT=.075
A=[(64,1),(64,1),(65,1),(67,1),(67,1),(65,1),(64,1),(62,1),(60,1),(60,1),(62,1),(64,1),(64,1.5),(62,.5),(62,2)]
SONG=A+A[:12]+[(62,1.5),(60,.5),(60,2)]
T0=.85;DY=1.25;Y1=7.75
XR=[-2.12,-1.27,-.42,.43,1.24]
def build():
    H=[];t=T0;d=1
    for i,(m,l) in enumerate(SONG):
        r,c=divmod(i,5);x=XR[c]*(1 if r%2==0 else -1);H.append(dict(t=t,m=m,x=x,y=Y1-r*DY,bar=i,main=1));t+=l*Q
        if l>1: H.append(dict(t=t-l*Q+l*Q/2,m=m,x=x,y=Y1-r*DY,bar=i,main=0))
    H.append(dict(t=t-Q,m=0,x=0.,y=.42,bar=-1,main=1)) if 0 else None
    TE=t     # fine melodia; la palla va nella ciotola
    last=H[-1];H.append(dict(t=TE,m=0,x=-1.98,y=.40,bar=-1,main=1));return H,TE
H,TE=build();N=len(SONG)
C=np.array([[h['x'],h['y']] for h in H]);T=np.array([h['t'] for h in H]);dt=np.diff(T);d=np.diff(C,axis=0)
VO=np.stack([d[:,0]/dt,d[:,1]/dt+G*dt/2],1);VI=np.stack([VO[:,0],VO[:,1]-G*dt],1)   # uscita da i, arrivo a i+1
def pos(t):
    if t<=T[0]: u=T[0]-t;return np.array([C[0,0]-0.0*u,C[0,1]+5.2*u]) if u>0 else C[0]
    if t>=T[-1]:
        # si assesta nella vaschetta
        u=t-T[-1];b=0;v=3.0;y=0
        while u>2*v/G and v>.2: u-=2*v/G;v*=.45
        y=max(0,v*u-.5*G*u*u) if v>.2 else 0;w=t-T[-1];return np.array([C[-1,0]+1.98*(1-np.exp(-w*1.15)),C[-1,1]+y])
    i=np.searchsorted(T,t,'right')-1;u=t-T[i];return C[i]+VO[i]*u+np.array([0,-.5*G*u*u])
def ang(i):   # inclinazione della barra dalla riflessione
    k=[j for j,h in enumerate(H) if h['bar']==i and h['main']][0];vi=VI[k-1] if k else np.array([0,-6.]);k2=[j for j,h in enumerate(H) if h['bar']==i][-1];n=VO[k2]-(vi if k2==k else VI[k2-1]);n/=np.linalg.norm(n)
    if k2!=k: n=np.array([n[0]*.5,n[1]]);n/=np.linalg.norm(n)
    return -np.arctan2(n[0],n[1])
ANG=[float(np.clip(ang(i),-.33,.33)) for i in range(N)]
BAR=[]
for i in range(N):
    h=[h for h in H if h['bar']==i][0];a=ANG[i];n=np.array([-np.sin(a),np.cos(a)]);c=np.array([h['x'],h['y']])-n*(R0+HT);hl=.235 if i%5==4 else .285;BAR.append((c[0],c[1],a,hl))
COL=[np.array(colorsys.hsv_to_rgb((.99+.80*i/(N-1))%1,.86,1.))**1.6 for i in range(N)]
def course_():
    t=Track()
    for x,y,a,hl in BAR: t.box(x,y,a,hl,HT,.06,.60,4,.045)
    t.ramp(-2.22,.265,2.0,.265,0);t.stop(-2.24,.20,.66);t.stop(2.02,.20,.66);t.pin=None;return t
if __name__=='__main__':
    D,M,lo,h=sdf(course_(),pin=False);w=[]
    for t in np.arange(T0-.4,TE+1.5,1/240):
        p=pos(t);q=((np.array([p[0],p[1],.33])-lo)/h);q=np.clip(q,0,np.array(D.shape)-2).astype(int);w.append((D[tuple(q)]-R0,t,p))
    w.sort(key=lambda x:x[0]);print('durata melodia',TE,'inclinazioni',np.round(ANG,2));[print(round(float(a),3),round(b,2),np.round(c,2)) for a,b,c in w[:300:25]]

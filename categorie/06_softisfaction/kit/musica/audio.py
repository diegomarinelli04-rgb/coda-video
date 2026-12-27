import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
from song import *
END=TE+3.4;TW=TE+.95;SR=48000;NF=int(END*60);n=NF*800;pi=np.pi;rng=np.random.default_rng(2)
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x);t_=lambda d:np.arange(int(d*SR))/SR;hz=lambda m:440*2**((m-69)/12)
B={k:np.zeros((n+5*SR,2)) for k in('mel','bass','fx')}
def add(k,T,x,g,pan=0):
    a=(np.clip(pan,-1,1)+1)*pi/4;i=int(T*SR);e=min(len(x),len(B[k])-i);B[k][i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[k][i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
def chime(m,v=1):   # barra di marimba con un filo di carillon
    f=hz(m);t=t_(2.0);x=np.sin(2*pi*f*t)*np.exp(-t/.40)+.22*v*np.sin(2*pi*3.93*f*t)*np.exp(-t/.075)+.10*v*np.sin(2*pi*9.2*f*t)*np.exp(-t/.022)+.30*np.sin(2*pi*2*f*t+.4)*np.exp(-t/.55)
    x+=flt(rng.normal(size=len(t)),[1200,5200],'band')*np.exp(-t/.004)*.30*v;x[:30]*=np.linspace(0,1,30);x[-3000:]*=np.linspace(1,0,3000);return x
def low(m):
    f=hz(m);t=t_(2.4);x=np.sin(2*pi*f*t)*np.exp(-t/.75)+.25*np.sin(2*pi*2*f*t)*np.exp(-t/.4)+.08*np.sin(2*pi*3.9*f*t)*np.exp(-t/.08);x*=np.minimum(1,t/.006);x[-3000:]*=np.linspace(1,0,3000);return x
for h in H:
    if h['bar']<0: continue
    pan=h['x']/3
    if h['main']: add('mel',h['t'],chime(h['m']+12),.34,pan);add('mel',h['t']+.002,chime(h['m']+24,.5),.07,-pan)
    else: add('mel',h['t'],chime(h['m']+12,.4),.10,pan)
# accompagnamento: due note calde per battuta
CH=['C','C','C','G','C','C','C','GC'];R={'C':(48,55,64),'G':(43,55,62)}
for b,c in enumerate(CH):
    for k in range(2):
        a=c[min(k,len(c)-1)];r=R[a];T=T0+(b*4+k*2)*Q;add('bass',T,low(r[0]),.26);add('bass',T+Q,low(r[1]),.10,.3);add('bass',T+Q,low(r[2]),.07,-.3)
# perline di vetro: fruscio brillante a ogni colpo
def gl(f): t=t_(.10);x=(np.sin(2*pi*f*t)*np.exp(-t/.018)+.4*np.sin(2*pi*1.71*f*t)*np.exp(-t/.009));x[:20]*=np.linspace(0,1,20);return x
for h in H:
    if h['bar']<0: continue
    for _ in range(6 if h['main'] else 2): add('fx',h['t']+rng.uniform(.02,.30),gl(rng.uniform(3200,6800)),rng.uniform(.010,.026),rng.uniform(-.8,.8))
t=t_(.4);kn=np.sin(2*pi*210*t)*np.exp(-t/.05)+.5*np.sin(2*pi*505*t)*np.exp(-t/.025)
for d,g in((0,.40),(.30,.18),(.435,.08)): add('fx',TE+d,kn,g,-.5)
t=t_(1.6);ro=flt(rng.normal(size=len(t)),[180,900],'band');ro/=ro.std();add('fx',TE+.45,ro*np.exp(-t/.7)*np.minimum(1,t/.05),.020)
for i,m in enumerate([60,64,67,72,76,79,84,88,91,96]): add('mel',TW+i*.062,chime(m),.13,(i-4.5)*.17)
for m in(48,55,60,64,67,72): add('bass',TW+1.05,low(m),.15,(m-60)/40);
for m in(72,76,79,84): add('mel',TW+1.05,chime(m),.12,(m-78)/12)
w=np.stack([flt(rng.normal(size=n),[300,2200],'band') for _ in(0,1)],1);w=w/w.std()*.004
t=t_(2.2);ir=np.stack([flt(rng.normal(size=len(t)),5200,'low') for _ in(0,1)],1)*np.exp(-t/.42)[:,None]*np.minimum(1,t/.008)[:,None];ir/=np.sqrt((ir**2).sum(0));wet=lambda b:np.stack([fftconvolve(b[:,c],ir[:,c])[:n] for c in(0,1)],1)
X=sum(b[:n] for b in B.values())+w+.30*wet(B['mel'])+.16*wet(B['bass'])+.25*wet(B['fx']);X=flt(X.T,35,'high').T;X*=.62/np.percentile(np.abs(X),99.8);a=np.abs(X);X=np.where(a>.55,np.sign(X)*(.55+.25*np.tanh((a-.55)/.25)),X);X[-30000:]*=np.linspace(1,0,30000)[:,None]
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((X*32767).astype('<i2').tobytes());o.close()

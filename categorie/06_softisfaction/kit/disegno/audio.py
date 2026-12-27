import numpy as np,wave,film
from scipy.signal import butter,sosfilt,fftconvolve
from scena import *
film.setup();NF=film.NF;TF=film.TF;SR=48000;n=NF*800;pi=np.pi;rng=np.random.default_rng(4)
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x);t_=lambda d:np.arange(int(d*SR))/SR;hz=lambda m:440*2**((m-69)/12)
X=np.zeros((n+6*SR,2));Y=np.zeros_like(X)
def add(B,T,x,g,pan=0):
    a=(np.clip(pan,-1,1)+1)*pi/4;i=int(T*SR);e=min(len(x),len(B)-i);B[i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
def bar(m):
    f=hz(m);t=t_(1.4);x=np.sin(2*pi*f*t)*np.exp(-t/.34)+.18*np.sin(2*pi*3.93*f*t)*np.exp(-t/.06)+.22*np.sin(4*pi*f*t)*np.exp(-t/.3);x[:40]*=np.linspace(0,1,40);x[-3000:]*=np.linspace(1,0,3000);return x
BARS={m:bar(m) for m in range(55,100)}
def tick(f,d): t=t_(.09);x=np.sin(2*pi*f*t)*np.exp(-t/d)+.45*np.sin(2*pi*1.83*f*t)*np.exp(-t/(d*.5));x[:14]*=np.linspace(0,1,14);return x
TK=[tick(f,.013) for f in np.linspace(2300,5200,24)]
t=t_(.12);KN=np.sin(2*pi*620*t)*np.exp(-t/.012)+.6*np.sin(2*pi*1450*t)*np.exp(-t/.006)
E=np.fromfile('ev.bin','f4').reshape(-1,6)
# accordi lenti che cambiano: i pioli suonano solo note dell'accordo del momento
CH=[(60,64,67,71,74),(57,60,64,67,71),(65,69,72,76,79),(62,67,69,74,79)];SEG=3.3
last=-1
for T,ty,i,x,y,v in E:
    ch=CH[int(T/SEG)%4];pan=x/2.4
    if ty==1:
        k=int((x+2.1)/4.2*9.99);m=ch[k%5]+12*(k//5)
        if T-last>.085 and v>.9: add(X,T,BARS[int(np.clip(m+12,55,99))],.050+.022*min(v,3),pan);last=T
        add(Y,T,KN,.016*min(v,3),pan)
    elif ty==2: add(Y,T,TK[rng.integers(24)],.013*min(v,4),pan)
    else: add(Y,T,KN,.05*min(v,4),pan)
def pad(ns,d):
    t=t_(d);x=np.zeros((len(t),2))
    for m in ns:
        for c in(0,1): x[:,c]+=np.sin(2*pi*hz(m)*(1+(c-.5)*.0016)*t+m)+.22*np.sin(4*pi*hz(m)*t+c)
    e=np.minimum(1,t/1.1)*np.minimum(1,(d-t)/1.3);return x*e[:,None]/len(ns)
for k in range(int(TF/SEG)+1):
    p=pad([CH[k%4][0]-12]+[m for m in CH[k%4][:4]],SEG+1.3);i=int(k*SEG*SR);e=min(len(p),len(X)-i);X[i:i+e]+=p[:e]*.085
for i,m in enumerate([60,64,67,72,76,79,84,88]): add(X,TF+i*.05,BARS[m],.17,(i-3.5)*.2)
for m in(48,55,60,64,72,76): 
    tt=t_(3);x=np.sin(2*pi*hz(m)*tt)*np.exp(-tt/1.0)*np.minimum(1,tt/.01);add(X,TF+.42,x,.12,(m-60)/30)
w=np.stack([flt(rng.normal(size=n),[300,2200],'band') for _ in(0,1)],1);w=w/w.std()*.004
t=t_(2.4);ir=np.stack([flt(rng.normal(size=len(t)),5200,'low') for _ in(0,1)],1)*np.exp(-t/.5)[:,None]*np.minimum(1,t/.008)[:,None];ir/=np.sqrt((ir**2).sum(0));wet=lambda b:np.stack([fftconvolve(b[:,c],ir[:,c])[:n] for c in(0,1)],1)
Z=X[:n]+Y[:n]+w+.34*wet(X)+.14*wet(Y);Z=flt(Z.T,38,'high').T;Z*=.60/np.percentile(np.abs(Z),99.8);a=np.abs(Z);Z=np.where(a>.55,np.sign(Z)*(.55+.25*np.tanh((a-.55)/.25)),Z);Z[:2000]*=np.linspace(0,1,2000)[:,None];Z[-36000:]*=np.linspace(1,0,36000)[:,None]
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((Z*32767).astype('<i2').tobytes());o.close()

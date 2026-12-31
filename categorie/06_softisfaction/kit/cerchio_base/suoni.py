"""suoni in comune per i cerchi: piste stereo, filtri, uscita. from suoni import *; setup(durata) ; add(...) ; master(loop)"""
import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;rng=np.random.default_rng(6);TA=3*SR
t_=lambda d:np.arange(int(d*SR))/SR
def setup(D):
    global N,B;N=int(round(D*SR));B=[np.zeros((N+TA,2)) for _ in range(3)];return B
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def add(b,t,x,g,pan=0.):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    e=min(len(x),N+TA-i)
    if e<=0: return
    a=(np.clip(pan,-1,1)+1)*np.pi/4;B[b][i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[b][i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
def fade(x,a=60,b=900): x=x.copy();x[:a]*=np.linspace(0,1,a);b=min(b,len(x));x[-b:]*=np.linspace(1,0,b);return x
def noise(d,lo,hi): x=flt(rng.normal(size=int(d*SR)),[lo,hi],'band');return x/x.std()
PEN=[0,2,4,7,9];nt=lambda k,b=196:b*2**((PEN[k%5]+12*(k//5))/12)
pan=lambda x:float((x-540)/520)*.7
def modes(f,R,d):   # R: (rapporto, ampiezza, decadimento)
    t=t_(d);return fade(sum(a*np.sin(2*np.pi*f*r*t+r*3)*np.exp(-t/q) for r,a,q in R))
def plop(f,w=1.):
    t=t_(.26);p=2*np.pi*np.cumsum(f*(1+1.5*(1-np.exp(-t/.035))))/SR;return fade(np.sin(p)*np.exp(-t/.045)*np.minimum(1,t/.003)+w*.30*noise(.26,900,4200)*np.exp(-((t-.008)/.007)**2))
def vetro(f,h=1.): return modes(f,[(1,1,.055*h),(2.32,.45,.035*h),(4.25,.28,.020*h),(6.6,.12,.010*h)],.30)+0
def master(loop=True,rev=(.26,.14,.26),pk=.80,lev=-19):
    t=t_(1.3);ir=np.stack([flt(rng.normal(size=len(t)),4800,'low') for _ in(0,1)],1)*np.exp(-t/.26)[:,None]*np.minimum(1,t/.004)[:,None];ir/=np.sqrt((ir**2).sum(0))
    rv=lambda b,g:g*np.stack([fftconvolve(b[:,c],ir[:,c])[:len(b)] for c in(0,1)],1)
    X=sum(B)+sum(rv(b,g) for b,g in zip(B,rev));X=flt(X.T,34,'high').T;o=X[:N].copy()
    if loop: o[:TA]+=X[N:N+TA]
    def env(x,w): c=np.cumsum(np.r_[0,x]);w=int(w*SR);i=np.arange(len(x));return (c[np.minimum(i+w//2,len(x))]-c[np.maximum(i-w//2,0)])/w
    rm=np.sqrt(env((flt(o.T,120,'high').T**2).mean(1),1.8)+1e-9);g=(10**(lev/20)/rm)**.65;g/=np.median(g);o*=np.clip(g,.5,2.2)[:,None]
    o*=.50/np.percentile(np.abs(o),99.7);q=np.minimum(1,pk/np.maximum(np.abs(o).max(1),1e-6));q=uniform_filter1d(minimum_filter1d(q,480),480);o*=q[:,None];o=flt(o.T,15000,'low').T
    o[:240]*=np.linspace(0,1,240)[:,None];o[-240:]*=np.linspace(1,0,240)[:,None]
    w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes());w.close()

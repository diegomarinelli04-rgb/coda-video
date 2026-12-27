import numpy as np,wave,numba,sys
from film import *
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rng=np.random.default_rng(8);n=int(N/60*SR);TA=4*SR;B=np.zeros((n+TA,2));t_=lambda d:np.arange(int(d*SR))/SR
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def add(t,x,g,pan=0):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    e=min(len(x),n+TA-i)
    if e<=0: return
    a=(np.clip(pan,-1,1)+1)*np.pi/4;B[i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
@numba.njit
def sweep(x,f,q):
    y=np.zeros(len(x));lo=ba=0.
    for i in range(len(x)):
        F=2*np.sin(np.pi*min(f[i],9000)/48000);lo+=F*ba;hi=x[i]-lo-ba/q;ba+=F*hi;y[i]=ba
    return y/q
def fade(x,a=48,b=800): x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b);return x
def metal(f,d=1.,br=1.):   # sfera piena d'oro sulla griglia d'acciaio
    t=t_(1.8*d);x=np.zeros(len(t))
    for r,a,q in ((1,1,.55),(1.51,.55,.42),(2.76,.5,.30),(4.07,.34*br,.20),(5.40,.25*br,.13),(8.93,.14*br,.07)): x+=a*np.sin(2*np.pi*f*r*t+r*2)*np.exp(-t/(q*d))
    x+=1.5*np.sin(2*np.pi*(74*t+1.1*(1-np.exp(-t/.02))))*np.exp(-t/.09)+flt(rng.normal(size=len(t)),[1500,8000],'band')*np.exp(-t/.0035)*.9*br;return fade(x)
def rattle():   # sbarre che vibrano
    t=t_(.5);x=np.zeros(len(t))
    for j in range(9): i=int((.012*j**1.5+rng.random()*.006)*SR);u=t[:len(t)-i];x[i:]+=np.sin(2*np.pi*rng.uniform(1900,3400)*u)*np.exp(-u/.03)*.5*np.exp(-j/4)
    return fade(x)
def thud(s,big=1.):
    t=t_(.7);p=2*np.pi*np.cumsum(52+105*np.exp(-t/(.035+.03*s)))/SR;x=np.sin(p)*np.exp(-t/(.12+.08*s))*big*1.2+flt(rng.normal(size=len(t)),700,'low')*np.exp(-t/.025)*.7
    e=np.minimum(1,t/.02)*np.exp(-t/(.08+.12*s));y=sweep(rng.normal(size=len(t)),320+1100*np.exp(-t/.07)+420*s*np.exp(-((t-.18)/.07)**2),6.);x+=y/np.abs(y).max()*e*1.1*s;return fade(x)
def drop(f0,d=.055):
    t=t_(.24);f=f0*(1+1.7*(1-np.exp(-t/.05)));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/d)*np.minimum(1,t/.002);x+=.25*np.sin(2*np.pi*f0*3.1*t)*np.exp(-t/.03);return fade(x)
def ping(f): t=t_(.9);return fade((np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.08))*np.exp(-t/.22))
PENT=[349,392,440,523,587,698,784,880]
inv=lambda r,s:next((k/60 for k in range(600) if tmap(r,k/60)>=s),9.)
for r in range(5):
    b=ST[r]/60;s=r/4
    t=t_(.34);w=flt(rng.normal(size=len(t)),[350,2600],'band')*np.sin(np.pi*t/.34)**2;add(b,w,.07)     # arrivo
    if r==0:
        for q,v in REV: add(b+q-.18,metal(392,.45+.5*min(1,v/4)),.30*(v/5)**.9);add(b+q-.18+.004,rattle(),.05*(v/5))
        j=1
        while True:   # tintinnio dell'anello che si assesta
            u=(-26+np.sqrt(676+36*np.pi*j))/18;j+=1
            if u>1.9: break
            add(b+TI-.18+u,metal(784+30*(j%3),.16,1.2),.11*np.exp(-2.0*u),.35*np.sin(j))
        continue
    ti=b+inv(r,TI);add(ti,thud(s,[1,1.1,1.15,1.1,.9][r]),.46);add(ti,metal(392,.6,.4),.11*(1-s)+.02);add(ti+.004,rattle(),.05*(1-s)+.01)
    A=SRC[r];K=np.arange(len(A));P=np.stack([dec(A[k][::25]) for k in K]);cy=P[...,1].mean(1)
    fr=np.arange(int(LEN[r]*60));sk=np.array([tmap(r,k/60) for k in fr])*60;sk=np.minimum(sk,len(A)-1)
    if r in (1,2):   # tremolio gommoso: segue l'altezza del baricentro
        y=np.interp(sk,K,cy);v=np.gradient(y,1/60);k0=int(inv(r,TI)*60);z=np.where((v[1:]>0)!=(v[:-1]>0))[0];z=z[z>k0+3]
        for j,k in enumerate(z[:9]):
            g=np.clip(np.ptp(y[max(0,k-9):k+9])/.35,0,1);u=t_(.22);f=(150+45*(j%2))*(1+.35*np.sin(np.pi*u/.22));add(b+k/60-.05,fade(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*u/.22)**1.3),.24*g)
            if j%2 and g>.12: add(b+k/60,thud(s*.6,.7),.24*g);add(b+k/60,rattle(),.05*g)
        tt=np.arange(int((LEN[r]-k0/60)*SR))/SR+k0/60;am=np.clip(np.interp(tt,fr/60,np.abs(v))/2.2,0,1)**.8*np.minimum(1,(tt-tt[0])/.05);y2=sweep(rng.normal(size=len(tt)),420+350*np.interp(tt,fr/60,np.abs(v)),5.);add(b+k0/60,y2/np.abs(y2).max()*am,.20*s)
    else:
        low=(P[...,1]<1.28).mean(1);L_=np.interp(sk,K,low);fl=np.clip(np.gradient(L_,1/60),0,None);fl=np.convolve(fl,np.ones(5)/5,'same');fn=fl/(fl.max()+1e-9)
        nd=[5,34][0] if 0 else 0
        acc=0.;nn=[46,30][r-3]
        for k in fr:   # una goccia ogni tot di oro arrivato nella vasca
            acc+=fl[k]/60*nn
            while acc>1:
                acc-=1;lv=L_[k];f=PENT[int(np.clip(lv*5+rng.integers(0,3),0,7))]
                add(b+k/60+rng.random()*.016,drop(rng.uniform(210,330)*(1+.7*lv)),.24 if r==3 else .15,rng.uniform(-.5,.5));add(b+k/60+rng.random()*.01,ping(f*(1 if r==3 else 2)),.085 if r==3 else .06,rng.uniform(-.6,.6))
        tt=np.arange(int(LEN[r]*SR))/SR;am=np.interp(tt,fr/60,fn);lv=np.interp(tt,fr/60,L_);y=sweep(rng.normal(size=len(tt)),(300 if r==3 else 420)+700*lv**1.3+50*np.sin(2*np.pi*5*tt),4.);y/=np.abs(y).max();add(b,y*am**.7,.22 if r==3 else .46)
        if r==4:
            h=flt(rng.normal(size=len(tt)),[1800,6000],'band');add(b,h/np.abs(h).max()*am,.12);T=0.
            while T<LEN[4]-.1:
                a=float(np.interp(T,fr/60,fn));T+=rng.exponential(1/(3+80*a))
                if rng.random()<a+.06: add(b+T,drop(rng.uniform(300,760)*(1+np.interp(T,fr/60,L_)),.02),rng.uniform(.03,.10)*(.4+a),rng.uniform(-.6,.6))
            for j,f in enumerate((523,698,880,1047)): add(b+inv(4,TI)+2.55+.16*j,ping(f),.075,[-.4,.4,-.2,.2][j])
t=t_(1.7);ir=np.stack([flt(rng.normal(size=len(t)),5200,'low') for _ in (0,1)],1)*np.exp(-t/.36)[:,None]*np.minimum(1,t/.004)[:,None];ir/=np.sqrt((ir**2).sum(0))
M=B+.26*np.stack([fftconvolve(B[:,c],ir[:,c])[:len(B)] for c in (0,1)],1);M=flt(M.T,30,'high').T;o=M[:n].copy();o[:int(1.5*SR)]+=M[n:n+int(1.5*SR)]
rms=np.array([np.sqrt((o[int(ST[r]/60*SR):int(ST[r+1]/60*SR)]**2).mean()) for r in range(5)]);xs=[];ys=[]
for r in range(5): v=(np.array([.85,.95,1,1,1.05])[r]*rms.mean()/rms[r])**.7;xs+=[ST[r]/60+.03,ST[r+1]/60-.2];ys+=[v,v]
o*=np.interp(np.arange(n)/SR,xs,ys)[:,None];o*=.85/np.percentile(np.abs(o),99.9);a=np.abs(o);o=np.where(a>.6,np.sign(o)*(.6+.27*np.tanh((a-.6)/.27)),o);o[:40]*=np.linspace(0,1,40)[:,None];o[-40:]*=np.linspace(1,0,40)[:,None]
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
print([round(20*np.log10(np.sqrt((o[int(ST[r]/60*SR):int(ST[r+1]/60*SR)]**2).mean())),1) for r in range(5)])

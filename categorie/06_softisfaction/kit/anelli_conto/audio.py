import numpy as np,wave,film
from scipy.signal import butter,sosfilt,fftconvolve
film.setup(False);E=film.E;NF=film.NF;TF=film.TF;TE_=film.TE_;SR=48000;n=NF*800;pi=np.pi;rng=np.random.default_rng(4)
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x);t_=lambda d:np.arange(int(d*SR))/SR;hz=lambda m:440*2**((m-69)/12)
X=np.zeros((n+6*SR,2));Y=np.zeros_like(X)
def add(B,T,x,g,pan=0):
    a=(np.clip(pan,-1,1)+1)*pi/4;i=int(T*SR);e=min(len(x),len(B)-i);B[i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
def bell(m,v=1):   # perlina di vetro intonata, corpo di marimba
    f=hz(m);t=t_(1.8);x=np.sin(2*pi*f*t)*np.exp(-t/.42)+.30*np.sin(4*pi*f*t+.4)*np.exp(-t/.40)+.20*v*np.sin(2*pi*3.93*f*t)*np.exp(-t/.09)+.10*v*np.sin(2*pi*6.7*f*t)*np.exp(-t/.05)
    x+=flt(rng.normal(size=len(t)),[1500,6500],'band')*np.exp(-t/.004)*.35*v;x[:30]*=np.linspace(0,1,30);x[-3000:]*=np.linspace(1,0,3000);return x
# melodia di pubblico dominio (Grieg, 1875): ogni urto suona la nota dopo
TH=[55,60,60,60,64,62,60,62,64,60,60,64,67,69,69,67,64,64,60,62,60,62,64,60,57,57,55,60];ME=TH+[m+12 for m in TH]*4   # Auld Lang Syne, tradizionale
hits=E[E[:,1]==1];print('urti',len(hits))
for k,h in enumerate(hits):
    m=ME[k];p=h[3]/2.6;add(X,h[0],bell(m+12),.30+.05*min(h[5],5)/5,p);add(X,h[0],bell(m,.2),.13,-p*.5)
def tick(f,d): t=t_(.10);x=np.sin(2*pi*f*t)*np.exp(-t/d)+.45*np.sin(2*pi*1.71*f*t)*np.exp(-t/(d*.5));x[:14]*=np.linspace(0,1,14);return x
TK=[tick(f,.015) for f in np.linspace(2600,6400,30)];t=t_(.12);KN=np.sin(2*pi*540*t)*np.exp(-t/.012)+.6*np.sin(2*pi*1320*t)*np.exp(-t/.006)
# l'anello si scioglie: cascata di vetro + accordo che sale di anello in anello
SC=[60,62,64,67,69,72,74,76,79,84]
for r,T in enumerate(TE_):
    for _ in range(26+4*r): add(Y,T+rng.gamma(1.5,.075),TK[rng.integers(8,30)],rng.uniform(.012,.036),rng.uniform(-.8,.8))
    for j,q in enumerate((0,7,12)): add(X,T+.03+j*.045,bell(SC[r]+q),.13,(j-1)*.4)
    tt=t_(1.0);b=np.sin(2*pi*(95*tt-28*tt*tt))*np.exp(-tt/.13);add(Y,T,b,.20)
for T,ty,i,x,y,v in E:
    if ty==2: add(Y,T,TK[rng.integers(30)],.009*min(v,5),x/2.4)
    elif ty==3: add(Y,T,KN,.035*min(v,5),x/2.4)
    elif ty==5: add(Y,T,KN,.09*min(v,5),x/2.4);add(Y,T,bell(48),.10,x/2.4)
for j,m in enumerate([72,76,79,84,88,91,96]): add(X,TF+1.25+j*.075,bell(m),.15,(j-3)*.25)
for m in(48,55,60,67,72,76):
    tt=t_(3);x=np.sin(2*pi*hz(m)*tt)*np.exp(-tt/1.0)*np.minimum(1,tt/.01);add(X,TF+1.8,x,.10,(m-60)/30)
# fuochi: botto morbido lontano e crepitio
for d,x,y,_,_,_,_,_ in film.FW:
    T=TF+d;p=0 if x is None else (x-540)/600;s_=1.6 if x is None else 1.;t=t_(1.1);b=np.sin(2*pi*(78*t-22*t*t))*np.exp(-t/.16)+.5*flt(rng.normal(size=len(t)),[60,420],'band')*np.exp(-t/.13)*2.2;b[:60]*=np.linspace(0,1,60);add(Y,T,b,.17*s_,p*.6)
    c=flt(rng.normal(size=len(t)),[1800,7500],'band')*np.exp(-t/.09);add(Y,T,c,.05*s_,p)
    for _ in range(26): add(Y,T+.22+rng.gamma(2.,.16),TK[rng.integers(12,30)],rng.uniform(.004,.013),np.clip(p+rng.uniform(-.4,.4),-1,1))
w=np.stack([flt(rng.normal(size=n),[300,2200],'band') for _ in(0,1)],1);w=w/w.std()*.003
t=t_(2.4);ir=np.stack([flt(rng.normal(size=len(t)),5200,'low') for _ in(0,1)],1)*np.exp(-t/.45)[:,None]*np.minimum(1,t/.008)[:,None];ir/=np.sqrt((ir**2).sum(0));wet=lambda b:np.stack([fftconvolve(b[:,c],ir[:,c])[:n] for c in(0,1)],1)
Z=X[:n]+Y[:n]+w+.30*wet(X)+.16*wet(Y);Z=flt(Z.T,38,'high').T;Z*=.55/np.percentile(np.abs(Z),99.8);a=np.abs(Z);Z=np.where(a>.55,np.sign(Z)*(.55+.25*np.tanh((a-.55)/.25)),Z);Z[:400]*=np.linspace(0,1,400)[:,None];Z[-30000:]*=np.linspace(1,0,30000)[:,None]
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((Z*32767).astype('<i2').tobytes());o.close()

import wave
from film import *
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;rng=np.random.default_rng(12);n=int(N/60*SR);TA=4*SR;B=np.zeros((n+TA,2));t_=lambda d:np.arange(int(d*SR))/SR
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def add(t,x,g,pan=0.):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    e=min(len(x),n+TA-i);a=(np.clip(pan,-1,1)+1)*np.pi/4;B[i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
def fade(x,a=48,b=900): x=x.copy();x[:a]*=np.linspace(0,1,a);b=min(b,len(x));x[-b:]*=np.linspace(1,0,b);return x
def noise(d,lo,hi): x=flt(rng.normal(size=int(d*SR)),[lo,hi],'band');return x/x.std()
def clink(v):   # acciaio su blocco duro
    t=t_(1.3);x=np.zeros(len(t))
    for f,a,q in((1244,1,.26),(1866,.45,.17),(3110,.40,.11),(4850,.22,.06),(7100,.10,.03)): x+=a*np.sin(2*np.pi*f*t+f)*np.exp(-t/q)
    return fade(x*.8+1.1*np.sin(2*np.pi*(96*t+1.2*(1-np.exp(-t/.015))))*np.exp(-t/.06)+noise(1.3,1500,8000)*np.exp(-t/.0028)*.5,20)
def thud(s,big=1.):
    t=t_(.8);p=2*np.pi*np.cumsum(50+105*np.exp(-t/(.03+.035*s)))/SR;return fade(np.sin(p)*np.exp(-t/(.10+.12*s))*big*1.2+flt(rng.normal(size=len(t)),650,'low')*np.exp(-t/.025)*.6)
def squish(d,lo=260,hi=1500):
    t=t_(d);x=noise(d,lo,hi)[:len(t)];g=np.abs(flt(rng.normal(size=len(t)),38,'low'));g/=g.max();return fade(x*g**.7*np.minimum(1,t/.03)*np.exp(-t/(d*.35)),200,3000)
def bub(f,d=.05): t=t_(.26);p=2*np.pi*np.cumsum(f*(1+1.5*(1-np.exp(-t/.05))))/SR;return fade(np.sin(p)*np.exp(-t/d)*np.minimum(1,t/.003))
def ping(f): t=t_(1.1);return fade((np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.08))*np.exp(-t/.26)*np.minimum(1,t/.002))
inv=lambda r,s:next((k/240 for k in range(2400) if tmap(r,k/240)>=s),9.)
PEN=[262,294,330,392,440,523,587,659,784]
for r in range(5):
    b=ST[r]/60;s=r/4;w=noise(.55,300,2200)*np.sin(np.pi*np.clip(t_(.55)/.55,0,1))**2;add(b+.02,w,.030)
    fl=t_(TI/PRE);add(b+ENT,noise(len(fl)/SR+.01,250,1400)[:len(fl)]*(fl/fl[-1])**2.5,.035)   # aria che sale prima del contatto
    if r==0:
        for q,v in REV: add(b+inv(0,q),clink(v),.30*(v/7.5)**.9);add(b+inv(0,q),thud(0,.8),.30*(v/7.5))
        continue
    A,k=SIM[r];ti=b+inv(r,TI);add(ti,thud(s,[0,1.,1.1,1.2,1.2][r]),.55);add(ti+.01,squish(.5+.5*s),.10+.10*s)
    if r<3: add(ti,ping([0,196,147][r]),.10)
    fr=np.arange(0,LEN[r],1/120);sk=np.minimum(np.array([tmap(r,x) for x in fr])*120,len(k)-1);K=np.arange(len(k));vy=np.interp(sk,K,k[:,3]);act=np.interp(sk,K,k[:,6]);y=np.interp(sk,K,k[:,1])
    # rimbalzi successivi della sfera
    z=[j for j in range(2,len(vy)) if vy[j-1]<-.5 and vy[j]>vy[j-1]+.25 and fr[j]>inv(r,TI)+.35];last=-9
    for j in z:
        if fr[j]-last<.35: continue
        last=fr[j];g=min(1,abs(vy[j-1])/6);add(b+fr[j],thud(s*.7,.9),.42*g);add(b+fr[j]+.01,squish(.4),.10*g);
        if r<3: add(b+fr[j],ping([0,220,165][r]),.08*g)
    # tremolio: il blocco oscilla, il suono lo segue
    k0=int(inv(r,TI)*120);tt=np.arange(int((LEN[r]+.3-k0/120)*SR))/SR+k0/120;am=np.interp(tt,fr,act)/(act[k0:].max()+1e-6);dv=np.interp(tt,fr,np.gradient(act,1/120));lo,hi=[(0,0),(220,900),(160,800),(150,700),(180,1100)][r]
    x=noise(len(tt)/SR+.01,lo,hi)[:len(tt)];f0=[0,150,118,92,84][r];ph=2*np.pi*np.cumsum(f0*(1+.35*np.sin(2*np.pi*[0,7,5,3,2][r]*tt)*am))/SR;add(b+k0/120,fade((x*.55+np.sin(ph)*[0,.9,1.,.5,.35][r])*am**1.3*np.minimum(1,(tt-tt[0])/.05),200,6000),[0,.13,.15,.13,.15][r])
    if r>=3:
        T=inv(r,TI)+.15
        while T<LEN[r]-.25:
            a=float(np.interp(T,fr,act)/(act[k0:].max()+1e-6));T+=rng.exponential(1/(3+(16 if r==4 else 8)*a));add(b+T,bub(rng.uniform(170,420)*(1.25 if r==4 else 1)),rng.uniform(.05,.16)*(.35+a),rng.uniform(-.5,.5))
    if r==4:
        dep=next((x for x,v in zip(fr,y) if x>inv(4,TI) and v<TOP-RS*2.0),None)   # la sfera sparisce: bolla grossa
        if dep: add(b+dep,bub(105,.12),.65);[add(b+dep+.10+.09*j,ping(PEN[q]),.07,(-.4,.4,-.2,.2)[j]) for j,q in enumerate((3,5,7,8))]
t=t_(1.6);ir=np.stack([flt(rng.normal(size=len(t)),5000,'low') for _ in(0,1)],1)*np.exp(-t/.32)[:,None]*np.minimum(1,t/.004)[:,None];ir/=np.sqrt((ir**2).sum(0))
M=B+.25*np.stack([fftconvolve(B[:,c],ir[:,c])[:len(B)] for c in(0,1)],1);M=flt(M.T,32,'high').T;o=M[:n].copy();o[:TA]+=M[n:n+TA]
rms=np.array([np.sqrt((o[int(ST[r]/60*SR):int(ST[r+1]/60*SR)]**2).mean()) for r in range(5)]);xs=[];ys=[]
for r in range(5): v=(rms.mean()/rms[r])**.6;xs+=[ST[r]/60+.05,ST[r+1]/60-.1];ys+=[v,v]
o*=np.interp(np.arange(n)/SR,xs,ys)[:,None];o*=.62/np.percentile(np.abs(o),99.6);q=np.minimum(1,.80/np.maximum(np.abs(o).max(1),1e-6));o*=uniform_filter1d(minimum_filter1d(q,480),480)[:,None];o=flt(o.T,15000,'low').T;o[:120]*=np.linspace(0,1,120)[:,None];o[-120:]*=np.linspace(1,0,120)[:,None]
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes());w.close();print(rms.round(3))

import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;rng=np.random.default_rng(6);E=np.fromfile('ev.bin','f4').reshape(-1,5);M=np.fromfile('meta.bin','f4').reshape(-1,12);D=len(M)/60;N=int(round(D*SR));TA=3*SR
t_=lambda d:np.arange(int(d*SR))/SR
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
B=[np.zeros((N+TA,2)) for _ in range(3)]   # 0 palline 1 macchina 2 effetti
def add(b,t,x,g,pan=0.):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    e=min(len(x),N+TA-i)
    if e<=0: return
    a=(np.clip(pan,-1,1)+1)*np.pi/4;B[b][i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[b][i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
def fade(x,a=60,b=900): x=x.copy();x[:a]*=np.linspace(0,1,a);b=min(b,len(x));x[-b:]*=np.linspace(1,0,b);return x
def noise(d,lo,hi): x=flt(rng.normal(size=int(d*SR)),[lo,hi],'band');return x/x.std()
PEN=[0,2,4,7,9];nt=lambda k:196*2**((PEN[k%5]+12*(k//5))/12)
pan=lambda x:float((x-540)/520)*.7
def tock(f):   # gelatina che si tocca: nota tonda, corta
    t=t_(.22);return fade(np.sin(2*np.pi*f*t)*np.exp(-t/.045)+.25*np.sin(2*np.pi*f*2.01*t)*np.exp(-t/.02)+.10*np.sin(2*np.pi*f*3.9*t)*np.exp(-t/.008))
def plop(f,w=1.):   # si stacca: bolla che sale + schiocco bagnato
    t=t_(.26);p=2*np.pi*np.cumsum(f*(1+1.5*(1-np.exp(-t/.035))))/SR;return fade(np.sin(p)*np.exp(-t/.045)*np.minimum(1,t/.003)+w*.30*noise(.26,900,4200)*np.exp(-((t-.008)/.007)**2))
def squish(d,s):
    t=t_(d);n=flt(rng.normal(size=len(t)),[260,1500],'band');n/=n.std();g=np.abs(flt(rng.normal(size=len(t)),45,'low'));g/=g.max();return fade(n*g**.8*np.sin(np.pi*np.clip(t/d,0,1))**1.2*s,200,2000)
def clunk(v=1):
    t=t_(.9);x=np.sin(2*np.pi*(62*t+1.4*(1-np.exp(-t/.02))))*np.exp(-t/.11)*1.2
    for r,a,q in((1,.5,.16),(1.58,.34,.12),(2.24,.26,.09),(3.41,.16,.06),(4.7,.10,.035)): x+=a*np.sin(2*np.pi*318*r*t+r)*np.exp(-t/q)*.55
    return fade(x+noise(.9,700,5000)*np.exp(-t/.005)*.22*v)
def slide(d,up):   # stelo idraulico che scorre: olio, aria, un filo di metallo
    t=t_(d);u=t/d;e=np.sin(np.pi*np.clip(u,0,1))**.7;f=(70+34*u) if up else (104-34*u);h=np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(4*np.pi*np.cumsum(f)/SR)
    return fade((h*.30+noise(d,300,1500)*.16+noise(d,2500,7000)*.05)*e,400,2500)
TK=[tock(nt(k)) for k in range(18)]
def tick(hi):   # scappamento: due scattini di metallo e la cassa di legno
    t=t_(.16);f=1.0 if hi else .8;x=noise(.16,2200,7500)*np.exp(-t/.0032)*.42+np.sin(2*np.pi*2350*f*t)*np.exp(-t/.011)*.30+np.sin(2*np.pi*410*f*t)*np.exp(-t/.022)*.75
    k=int(.028*SR);y=x.copy();y[k:]+=.45*x[:-k];return fade(y)
def shing(d,v):   # filo che passa: acciaio leggero
    t=t_(d);x=sum(a*np.sin(2*np.pi*f*t+f) for f,a in((3120,.5),(4270,.34),(5630,.22),(7010,.12)));return fade((x*np.exp(-t/.09)+.8*noise(d,3000,9000)*np.exp(-t/.05))*np.minimum(1,t/.012)*v)
def bell(f,d):   # rintocco profondo
    t=t_(d);x=np.zeros(len(t))
    for r,a,q in((.5,.55,1),(1,1,.80),(1.2,.55,.55),(1.5,.30,.45),(2,.55,.38),(2.67,.22,.22),(3.01,.20,.18),(4.1,.12,.10)): x+=a*np.sin(2*np.pi*f*r*t+r*2)*np.exp(-t/(q*d*.42))
    return fade(x*np.minimum(1,t/.003)+.25*noise(d,900,5000)*np.exp(-t/.006),40,6000)
def swish(d):
    t=t_(d);return fade(noise(d,500,2600)*np.sin(np.pi*t/d)**2,600,2000)
# scatti dell'orologio: tutti all'inizio, poi uno ogni 2, 3... quando corre
lt=-9;l4=-9;c=0
for T,ty,x,r,v in E:
    ty=int(ty)
    if ty==3 and T-lt>.17:
        lt=T;c+=1;add(1,T,tick(c%2),.42 if T<9 else .40,-.12 if c%2 else .12)
    if ty==4 and r>17 and T-l4>.30-.12*min(1,T/10):
        l4=T;add(2,T,squish(.26,1),.05+.10*min(1,r/90),pan(x));add(1,T,shing(.35,1),.045+.05*min(1,r/90),pan(x))
    if ty==7: add(1,T-.004,clunk(1.2),.42,0);add(2,T,bell(220,2.6),.36,0);add(2,T+.004,bell(110,2.6),.22,0)
# fruscio della lancetta lunga: un soffio a ogni giro, piu' presente quando corre
th=np.unwrap(M[:,2]);w=M[:,7]
for k in range(1,13):
    i=int(np.argmax(th>=2*np.pi*k-.2)) 
    if i>0 and k<12: d=float(np.clip(2.2/max(w[i],1),.25,.9));add(1,i/60-d/2,swish(d),.02+.045*min(1,w[i]/6),0)
# divisioni: al massimo una ogni 22 ms, tono dal raggio; la scala sale col numero
last=-1
for T,_,x,r,n in E[E[:,1]==2]:
    if T-last<(.024 if n<250 else .034+.022*rng.random()): continue
    last=T;den=1/(1+n/60)**.50;f=float(np.interp(np.log(r),[np.log(8),np.log(98)],[720,150]))*rng.uniform(.95,1.06);add(0,T,plop(f*(rng.uniform(.6,1.25) if n>200 else 1)),.62*den,pan(x));add(0,T+.012,TK[int(np.clip(1+np.log2(max(n,1))*1.15+rng.integers(-3,4)*min(1,n/60),0,17))],.30*den,pan(x))
for ty in(0,1):
    e=E[E[:,1]==ty];s=(e[:,0]/.03).astype(int)
    for u in np.unique(s):
        q=e[s==u];q=q[np.argsort(-q[:,4]*q[:,3])][:2]
        for T,_,x,r,v in q:
            n=M[min(int(T*60),len(M)-1),1];g=min(v/500,1)**.8/(1+n/45)**.5;k=int(np.clip(np.interp(np.log(r),[np.log(8),np.log(98)],[14,2])+rng.integers(-1,2),0,17));add(0,T+rng.uniform(0,.008),TK[k] if ty==0 else tock(nt(max(0,k-3))*.5),(.24 if ty==0 else .34)*g,pan(x))
# fusione: risucchio e bolle che scendono fino a una sola
T8=float(E[E[:,1]==8][0,0]);T9=float(E[E[:,1]==9][0,0]);d=T9-T8+.1;t=t_(d);w=noise(d,220,1500)*(t/d)**1.6*np.clip((d-t)/.10,0,1);add(2,T8,fade(w),.085,0)
for q in range(64):
    u=.35+(d-.45)*rng.random()**.75;add(2,T8+u,plop(float(np.interp(u,[.3,d],[640,190]))*rng.uniform(.9,1.1),.4),.17*(.5+.5*u/d),rng.uniform(-.7,.7))
t=t_(.9);p=2*np.pi*np.cumsum(92+70*np.exp(-t/.05)+12*np.sin(2*np.pi*5.2*t)*np.exp(-t/.2))/SR;add(2,T9-.03,fade(np.sin(p)*np.exp(-t/.20)*np.minimum(1,t/.004)),.70,.3)
for j,k in enumerate((5,7,9,10)): x=tock(nt(k));add(2,T9+.02+.05*j,x,.13,(-.4,.4,-.2,.2)[j])
t=t_(1.3);ir=np.stack([flt(rng.normal(size=len(t)),4800,'low') for _ in(0,1)],1)*np.exp(-t/.26)[:,None]*np.minimum(1,t/.004)[:,None];ir/=np.sqrt((ir**2).sum(0))
rv=lambda b,g:g*np.stack([fftconvolve(b[:,c],ir[:,c])[:len(b)] for c in(0,1)],1)
X=B[0]+B[1]+B[2]+rv(B[0],.26)+rv(B[1],.14)+rv(B[2],.26);X=flt(X.T,34,'high').T;o=X[:N].copy();o[:TA]+=X[N:N+TA]   # la coda rientra all'inizio: loop
def env(x,w): c=np.cumsum(np.r_[0,x]);w=int(w*SR);i=np.arange(len(x));return (c[np.minimum(i+w//2,len(x))]-c[np.maximum(i-w//2,0)])/w
rm=np.sqrt(env((flt(o.T,120,'high').T**2).mean(1),1.8)+1e-9);g=(10**(-19/20)/rm)**.65;g/=np.median(g);g=np.clip(g,.5,1.9);o*=g[:,None]
o*=.50/np.percentile(np.abs(o),99.7);q=np.minimum(1,.80/np.maximum(np.abs(o).max(1),1e-6));q=uniform_filter1d(minimum_filter1d(q,480),480);o*=q[:,None];o=flt(o.T,15000,'low').T
o[:240]*=np.linspace(0,1,240)[:,None];o[-240:]*=np.linspace(1,0,240)[:,None]
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes());w.close()

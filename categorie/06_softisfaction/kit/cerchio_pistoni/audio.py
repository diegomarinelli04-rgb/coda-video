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
TK=[tock(nt(k)) for k in range(18)];go=E[E[:,1]==3]
for T,ty,x,r,v in E:
    ty=int(ty);n=M[min(int(T*60),len(M)-1),1]
    if ty==3: 
        j=np.where((E[:,1]==5)|(E[:,1]==7))[0];nx=E[j,0];nx=nx[nx>T];d=float(np.clip((nx[0] if len(nx) else T+.6)-T,.3,1.1));add(1,T,slide(d,1),.34,(-.0 if r==0 else .0))
    if ty==4: add(2,T,squish(.42,1),.13+.10*min(1,r/90),0)
    if ty==5: add(1,T-.004,clunk(),.40,0)
    if ty==6: add(1,T,slide(.5,0),.22,0);add(1,T,noise(.34,1800,6500)*np.exp(-t_(.34)/.07)*np.minimum(1,t_(.34)/.01),.020,0)
    if ty==7:
        add(1,T-.004,clunk(1.4),.50,0);t=t_(1.1);g=np.sin(2*np.pi*np.cumsum(88+7*np.sin(2*np.pi*6.5*t)-9*t)/SR)+.5*np.sin(2*np.pi*np.cumsum(177+13*np.sin(2*np.pi*6.5*t+1)-16*t)/SR)+.18*noise(1.1,300,900)*np.abs(np.sin(2*np.pi*13*t));add(1,T-.62,fade(g*np.sin(np.pi*t/1.1)**1.5,300,3000),.17,0)
# divisioni: al massimo una ogni 22 ms, tono dal raggio; la scala sale col numero
last=-1
for T,_,x,r,n in E[E[:,1]==2]:
    if T-last<.020: continue
    last=T;den=1/(1+n/60)**.42;f=float(np.interp(np.log(r),[np.log(14),np.log(98)],[560,150]))*rng.uniform(.95,1.06);add(0,T,plop(f),.62*den,pan(x));add(0,T+.012,TK[int(np.clip(1+np.log2(max(n,1))*1.7+rng.integers(0,3),0,17))],.26*den,pan(x))
for ty in(0,1):
    e=E[E[:,1]==ty];s=(e[:,0]/.03).astype(int)
    for u in np.unique(s):
        q=e[s==u];q=q[np.argsort(-q[:,4]*q[:,3])][:2]
        for T,_,x,r,v in q:
            n=M[min(int(T*60),len(M)-1),1];g=min(v/500,1)**.8/(1+n/45)**.5;k=int(np.clip(np.interp(np.log(r),[np.log(14),np.log(98)],[13,2])+rng.integers(-1,2),0,17));add(0,T+rng.uniform(0,.008),TK[k] if ty==0 else tock(nt(max(0,k-3))*.5),(.24 if ty==0 else .34)*g,pan(x))
# fusione: risucchio e bolle che scendono fino a una sola
T8=float(E[E[:,1]==8][0,0]);T9=float(E[E[:,1]==9][0,0]);d=T9-T8+.1;t=t_(d);w=noise(d,220,1500)*(t/d)**1.6*np.clip((d-t)/.10,0,1);add(2,T8,fade(w),.085,0)
for q in range(64):
    u=.35+(d-.45)*rng.random()**.75;add(2,T8+u,plop(float(np.interp(u,[.3,d],[640,190]))*rng.uniform(.9,1.1),.4),.17*(.5+.5*u/d),rng.uniform(-.7,.7))
t=t_(.9);p=2*np.pi*np.cumsum(92+70*np.exp(-t/.05)+12*np.sin(2*np.pi*5.2*t)*np.exp(-t/.2))/SR;add(2,T9-.03,fade(np.sin(p)*np.exp(-t/.20)*np.minimum(1,t/.004)),.85,0)
for j,k in enumerate((5,7,9,10)): x=tock(nt(k));add(2,T9+.02+.05*j,x,.13,(-.4,.4,-.2,.2)[j])
t=t_(1.3);ir=np.stack([flt(rng.normal(size=len(t)),4800,'low') for _ in(0,1)],1)*np.exp(-t/.26)[:,None]*np.minimum(1,t/.004)[:,None];ir/=np.sqrt((ir**2).sum(0))
rv=lambda b,g:g*np.stack([fftconvolve(b[:,c],ir[:,c])[:len(b)] for c in(0,1)],1)
X=B[0]+B[1]+B[2]+rv(B[0],.26)+rv(B[1],.14)+rv(B[2],.26);X=flt(X.T,34,'high').T;o=X[:N].copy();o[:TA]+=X[N:N+TA]   # la coda rientra all'inizio: loop
def env(x,w): c=np.cumsum(np.r_[0,x]);w=int(w*SR);i=np.arange(len(x));return (c[np.minimum(i+w//2,len(x))]-c[np.maximum(i-w//2,0)])/w
rm=np.sqrt(env((flt(o.T,120,'high').T**2).mean(1),1.8)+1e-9);g=(10**(-19/20)/rm)**.65;g/=np.median(g);g=np.clip(g,.5,2.2);o*=g[:,None]
o*=.50/np.percentile(np.abs(o),99.7);q=np.minimum(1,.80/np.maximum(np.abs(o).max(1),1e-6));q=uniform_filter1d(minimum_filter1d(q,480),480);o*=q[:,None];o=flt(o.T,15000,'low').T
o[:240]*=np.linspace(0,1,240)[:,None];o[-240:]*=np.linspace(1,0,240)[:,None]
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes());w.close()

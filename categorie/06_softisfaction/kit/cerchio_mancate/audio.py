import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,sosfiltfilt
import wave
SR=48000;rng=np.random.default_rng(3)
E=np.fromfile('ev.bin','f4').reshape(-1,5);M=np.fromfile('meta.bin','f4').reshape(-1,16);D=len(M)/60
N=int(D*SR);TAIL=SR*4
print({int(k):int((E[:,1]==k).sum()) for k in np.unique(E[:,1])})
t_=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
class Bus:
    def __init__(s): s.b=np.zeros((N+TAIL,2),'f4')
    def add(s,t,x,g,pan=0.):
        i=int(t*SR)
        if i<0 or i>=N: return
        a=(pan+1)*np.pi/4;e=min(len(x),N+TAIL-i);s.b[i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;s.b[i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
pent=[0,3,5,7,10];note=lambda k:233.08*2**((pent[k%5]+12*(k//5))/12)
def marble(f,br):
    t=t_(.42);d=.16*(523/f)**.35
    x=np.sin(2*np.pi*f*t)*np.exp(-t/d)+.28*np.sin(2*np.pi*f*2.76*t+.4)*np.exp(-t/(d*.32))+.10*br*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.012)
    c=bp(rng.normal(size=len(t)),2500,7000)*np.exp(-t/.003)*.22*br
    x=x+c;x[:48]*=np.linspace(0,1,48);x[-2000:]*=np.linspace(1,0,2000);return x.astype('f4')
bank=[marble(note(k),1) for k in range(20)]
def wood(f):
    t=t_(.12);x=np.sin(2*np.pi*(f*t+f*.012*(1-np.exp(-t/.01))))*np.exp(-t/.028)+lp(rng.normal(size=len(t)),1800)*np.exp(-t/.006)*.5;x[:40]*=np.linspace(0,1,40);return x.astype('f4')
woods=[wood(f) for f in (170,220,280,350,430,520)]
def kof(r): return int(round(np.interp(np.log(r),[np.log(8.3),np.log(62)],[12,0])))
balls=Bus();cuts=Bus();mach=Bus();fx=Bus()
pan=lambda x:float(np.clip((x-540)/480,-1,1)*.65)
# palline: al massimo 3 suoni ogni 12 ms, i piu forti
for ty,mx,bk in ((0,2,'m'),(1,2,'w')):
    e=E[E[:,1]==ty];s=(e[:,0]/.016).astype(int)
    for u in np.unique(s):
        q=e[s==u];q=q[np.argsort(-q[:,4]*q[:,3]**.5)][:mx]
        for T,_,x,r,v in q:
            n=M[min(int(T*60),len(M)-1),1];den=1/(1+n/55)**.42
            g=min(v/1100,1)**.85*den*(r/62)**.18
            if bk=='m': k=int(np.clip(kof(r)+rng.integers(-2,3),0,19));balls.add(T+rng.uniform(0,.006),bank[k],.30*g,pan(x))
            else:
                k=int(np.clip(np.interp(r,[8.3,62],[5,0])+rng.integers(-1,2),0,5));balls.add(T,woods[k],.42*g,pan(x));k=int(np.clip(kof(r)-2,0,19));balls.add(T,bank[k],.09*g,pan(x))
# tagli
def slice_():
    t=t_(.16);n=rng.normal(size=len(t));x=bp(n,3800,9500)*np.exp(-((t-.018)/.016)**2)*.9+bp(n,1500,3500)*np.exp(-t/.02)*.25
    for f,a in ((2217,.10),(3520,.07),(4978,.04)): x+=a*np.sin(2*np.pi*f*rng.uniform(.99,1.01)*t)*np.exp(-t/.045)
    return x.astype('f4')
def pop(f):
    t=t_(.09);p=np.cumsum(f*(1+1.1*(1-np.exp(-t/.02))))/SR;return (np.sin(2*np.pi*p)*np.exp(-t/.022)*np.minimum(1,t/.002)).astype('f4')
sl=[slice_() for _ in range(8)];last=-1
for T,_,x,r,n in E[E[:,1]==2]:
    if T-last<.028: continue
    last=T;den=1/(1+n/70)**.5
    cuts.add(max(0,T-.012),sl[rng.integers(8)],.10*den,pan(x));cuts.add(T,pop(np.interp(r,[8,62],[700,240])),.42*den,pan(x))
    k=int(np.clip(2+np.log2(max(n,1))*1.4,0,19));cuts.add(T+.01,bank[k],.30*den,pan(x))
# forbici: scivolata dell'acciaio + scatto
def snip(f):
    t=t_(.30);n=rng.normal(size=len(t));x=bp(n,3200,9000)*np.exp(-((t-.048)/.026)**2)*.55
    c=np.zeros(len(t));q=int(.074*SR);u=t[:len(t)-q]
    for m,a_,d in ((1,.5,.05),(1.52,.35,.035),(2.31,.22,.022),(3.4,.12,.012)): c[q:]+=a_*np.sin(2*np.pi*f*m*u)*np.exp(-u/d)
    c[q:]+=bp(rng.normal(size=len(u)),1200,6000)*np.exp(-u/.004)*.9+.7*np.sin(2*np.pi*150*u)*np.exp(-u/.02);return (x+c).astype('f4')
sn=[snip(f) for f in (1570,1760,2093)]
def opn():
    t=t_(.34);return (bp(rng.normal(size=len(t)),2400,6500)*np.sin(np.pi*t/.34)**2).astype('f4')
op=opn()
TC=float(E[E[:,1]==10][0,0]);NM=E[E[:,1]==9]
for T,ty,x,r,_ in E[(E[:,1]==3)|(E[:,1]==4)]:
    if ty==3: mach.add(T,sn[int(r)],.20,pan(x))
    else: mach.add(T,op,.020,pan(x))
# mancate: respiro che sale, scatto a vuoto delle lame, colpo basso; ogni volta un po' piu su
def swell(d,lo,hi):
    t=t_(d);return (bp(rng.normal(size=len(t)),lo,hi)*(t/d)**2.2*np.clip((d-t)/.012,0,1)).astype('f4')
def thump(f):
    t=t_(.5);return (np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t/.025)))/SR)*np.exp(-t/.11)*np.minimum(1,t/.002)).astype('f4')
def ting(f):
    t=t_(1.1);return (sum(a_*np.sin(2*np.pi*f*m_*t)*np.exp(-t/d_) for m_,a_,d_ in ((1,.5,.34),(2.41,.3,.2),(3.9,.18,.12),(5.8,.1,.06)))*np.minimum(1,t/.0015)).astype('f4')
cuts.add(TC-.012,slice_(),.30);fx.add(TC,thump(74),.34)
tt=np.arange(N+TAIL)/SR;T2=float(M[np.argmax(M[:,9]==2),0]);T1=float(M[np.argmax(M[:,9]==1),0])
hum=lp(rng.normal(size=len(tt)),180)*np.clip((tt-.2)/2,0,1)*np.clip((T2-.12-tt)/.08,0,1);mach.b+=(hum*.05)[:,None].astype('f4')
# crepe
def crackle(k):
    x=np.zeros(int(.5*SR))
    for j in range(k):
        i=int(rng.exponential(.06)*SR);
        if i>len(x)-3000: continue
        u=np.arange(2600)/SR;f=rng.uniform(1800,6500);x[i:i+2600]+=rng.uniform(.2,1)*(np.sin(2*np.pi*f*u)*np.exp(-u/.007)+rng.normal(size=2600)*np.exp(-u/.0018)*.8)
    return x.astype('f4')
for T,_,x,r,v in E[E[:,1]==7]: fx.add(T,crackle(14+int(v)*7),.17+.03*v,rng.uniform(-.5,.5))
d=T2-T1;t=t_(d);r=lp(rng.normal(size=len(t)),160)*3.2+np.sin(2*np.pi*np.cumsum(42+26*(t/d)**2)/SR)*.6;r*=(t/d)**2*np.clip((d-.13-t)/.05,0,1);fx.add(T1,r.astype('f4'),.42)
# boom
for b in (balls,cuts): b.b*=np.clip((T2-.13-tt)/.06,0,1)[:,None].astype('f4')
t=t_(2.6);p=np.cumsum(30+62*np.exp(-t/.11))/SR;bm=np.sin(2*np.pi*p)*np.exp(-t/.55)*np.minimum(1,t/.004);bn=lp(rng.normal(size=len(t)),1400)*np.exp(-t/.16)*1.5+lp(rng.normal(size=len(t)),350)*np.exp(-t/.6)*2.0
fx.add(T2,(bm+.55*bn).astype('f4'),.80);fx.add(T2,crackle(60),.22,-.4);fx.add(T2+.02,crackle(60),.22,.4)
shimmer=Bus()
for _ in range(170):
    u=rng.gamma(1.6,.36);k=int(rng.integers(7,20));shimmer.add(T2+.05+u,bank[k],.085*np.exp(-u/1.3)*rng.uniform(.4,1),rng.uniform(-.9,.9))
# il tempo torna indietro: risucchio, note al contrario, poi la pallina e di nuovo intera
TR=T2+.98;d=D-TR;t=t_(d);w=bp(rng.normal(size=len(t)),220,1900)*(t/d)**2.6*np.clip((d-.03-t)/.02,0,1);fx.add(TR,w.astype('f4'),.75)
for q in range(70):
    u=d*(1-rng.random()**1.9*.95);k=int(np.interp(u,[0,d],[17,4])+rng.integers(-1,2));z=bank[max(0,k)][:int(.2*SR)][::-1]*np.linspace(0,1,int(.2*SR))**1.5;shimmer.add(max(TR,TR+u-.24),z.astype('f4'),.10*(.3+u/d),rng.uniform(-.8,.8))
fx.add(D-.06,pop(210),.55);fx.add(.0,thump(70),.22)
def ir(d,f):
    t=t_(d*1.6);x=np.stack([lp(rng.normal(size=len(t)),f) for _ in range(2)],1)*np.exp(-t/(d/3.2))[:,None]*np.minimum(1,t/.006)[:,None];return x/np.sqrt((x**2).sum(0))
def rev(b,i): return np.stack([fftconvolve(b[:,c],i[:,c])[:len(b)] for c in (0,1)],1)
A,Bv=ir(1.0,5200),ir(2.8,4200)
mix=balls.b+cuts.b+mach.b+fx.b*.95+shimmer.b
mix=mix+.24*rev(balls.b+cuts.b,A)+.10*rev(mach.b,A)+.34*rev(fx.b*.5+shimmer.b*1.6,Bv)
mix=hp(mix.T,28).T;mix=.75*mix+.25*lp(mix.T,6500).T
# la coda oltre la fine rientra sull'inizio: loop senza stacco
o=mix[:N].copy();k=int(1.2*SR);o[:k]+=mix[N:N+k]*np.linspace(1,0,k)[:,None]**1.5
def env(x,w):
    c=np.cumsum(np.r_[0,x]);w=int(w*SR);i=np.arange(len(x));return (c[np.minimum(i+w//2,len(x))]-c[np.maximum(i-w//2,0)])/w
rm=np.sqrt(env((lp(hp(o.T,150),9000).T**2).mean(1),1.6)+1e-9);tn=np.arange(N)/SR
tgt=10**(np.interp(tn,[0,TC,TC+3,T1-3,T1,T1+.8],[-19.5,-20,-19.5,-18.5,-18.5,-20])/20);g=np.clip(tgt/rm,.05,3.0);g=np.minimum(g,np.interp(tn,[0,TC,TC+2],[1.6,1.6,3.0]))
g0=np.where(tn<T1,g,0);gb=g[int(T1*SR)-1];g=np.where(tn<T1,g0,gb+(.8-gb)*np.clip((tn-T1)/1.0,0,1))
g=np.where(tn>=T2-.05,.95,g)
g=np.where(tn>D-.02,g,g);o*=g[:,None]
o*=1.0
a=np.abs(o);o=np.where(a>.6,np.sign(o)*(.6+.32*np.tanh((a-.6)/.32)),o)
# limitatore morbido con anticipo: niente picchi secchi che l'AAC fa sbordare
from scipy.ndimage import minimum_filter1d,uniform_filter1d
o=lp(o.T,15000).T;pk=np.abs(o).max(1);q=np.minimum(1,.50/np.maximum(pk,1e-6));q=uniform_filter1d(minimum_filter1d(q,480),480);o*=q[:,None]*1.30
o[:900]*=np.linspace(0,1,900)[:,None]**2;o[-60:]*=np.linspace(1,0,60)[:,None]
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
for i in range(0,int(D),2): print(i,round(20*np.log10(np.sqrt((o[i*SR:(i+2)*SR]**2).mean())),1),end=' | ')

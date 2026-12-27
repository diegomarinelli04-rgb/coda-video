import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;NF=2161;n=NF*800;TA=3*SR;rng=np.random.default_rng(4)
from numpy import pi
raw=np.fromfile('pos.bin','f4').reshape(-1,64,10);T0=173;E=np.fromfile('ev.bin','f4').reshape(-1,7);E[:,0]*=1.2
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
t_=lambda d:np.arange(int(d*SR))/SR
buf={k:np.zeros((n,2)) for k in('glass','wood','roll','air')}
def add(k,T,x,g,pan):   # circolare: la coda rientra all'inizio
    a=(np.clip(pan,-1,1)+1)*pi/4;i=(int(T*SR)+np.arange(len(x)))%n;buf[k][i,0]+=x*g*np.cos(a)*1.41;buf[k][i,1]+=x*g*np.sin(a)*1.41
def modes(fs,ds,gs,d):
    t=t_(d);x=sum(g*np.sin(2*pi*f*t+rng.uniform(0,6))*np.exp(-t/q) for f,q,g in zip(fs,ds,gs));x[:24]*=np.linspace(0,1,24);x[-200:]*=np.linspace(1,0,200);return x
# rotolio: rumore filtrato la cui forza e altezza seguono la velocita di ogni biglia
N=len(raw);P=raw[...,:3];live=raw[...,7]>0;V=np.zeros((N,64));V[1:]=np.linalg.norm(np.diff(P,axis=0),axis=2)*72;V[1:]*=live[1:]&live[:-1];V=np.minimum(V,9)
rad=np.hypot(P[...,0],P[...,2]);chute=(rad>1.95)|(P[...,1]>1.98);tt=np.arange(n+T0*800)/SR;fx=np.arange(N)/60
L=n+T0*800
def noise(lo,hi): x=flt(rng.normal(size=L),[lo,hi],'band');return x/x.std()
bam=[flt(noise(180,3000),[f*.93,f*1.07],'band')*g for f,g in((310,1.),(640,.8),(1080,.45))];bam=sum(b/b.std()*g for b,g in zip(bam,(1.,.7,.35)))
bowl=[sum(flt(noise(90,4000),[f*.8,f*1.2],'band')*1/1 *g for f,g in fs) for fs in(((150,1.2),(290,1.),(560,.5)),((190,1.),(380,1.),(760,.6)),((240,.8),(520,1.),(1100,.7)))];bowl=[b/b.std() for b in bowl]
R=np.zeros((L,2));tk=np.convolve(rng.normal(size=L//400+2),np.ones(3)/3,'same')
for m in range(64):
    if not live[:,m].any(): continue
    r=raw[live[:,m],m,7][0];env=lambda q:np.interp(tt,fx,np.convolve(q,np.ones(5)/5,'same'))
    vc=env(V[:,m]*chute[:,m]);vb=env(V[:,m]*~chute[:,m]);pan=np.interp(tt,fx,np.clip(P[:,m,0]/2.6,-.85,.85));a=(pan+1)*pi/4
    sh=int(rng.integers(0,L));roughn=1+.35*np.sin(2*pi*np.cumsum(np.interp(tt,fx,V[:,m]/(2*pi*r)))/SR)     # ogni giro si sente appena
    x=np.roll(bam,sh)*(vc/4)**1.5*.0115+np.roll(bowl[m%3],sh)*(vb/4)**1.4*.0135*roughn;R[:,0]+=x*np.cos(a)*1.41;R[:,1]+=x*np.sin(a)*1.41
pre=T0*800;buf['roll']+=R[pre:pre+n];buf['roll'][n-pre:]+=R[:pre]
# urti
for T,ty,x,z,r,v,c in E:
    if T>=NF/60: continue
    pan=x/2.2;s=.145/r
    if ty==2:
        f=2950*s*rng.uniform(.96,1.04);g=min(1,(v/3.2))**.75;add('glass',T,modes([f,f*1.72,f*2.61],[.028,.014,.007],[1,.5,.28],.16),.23*g,pan)
        k=t_(.006);add('glass',T,flt(rng.normal(size=len(k)),[3500,11000],'band')*np.exp(-k/.0011),.14*g,pan)
    elif ty==1:
        f=330*s*rng.uniform(.95,1.05);add('wood',T,modes([f,f*2.4,f*4.1],[.055,.028,.012],[1,.55,.3],.3),.24*min(1,v/3.5)**.8,pan)
# quando cade nel foro: legno cavo intonato (scala pentatonica), come una marimba morbida
hz=lambda m:440*2**((m-69)/12);S=[57,60,62,64,67,69,72,74,76];q=4
for T,ty,x,z,r,v,c in E[E[:,1]==3]:
    if T>=NF/60: continue
    q=int(np.clip(q+rng.choice([-2,-1,1,2]),0,8));f=hz(S[q]);add('wood',T+.10,modes([f,f*2,f*3.93,f*9.2],[.42,.12,.07,.015],[1,.10,.22,.10],1.6),.20,rng.uniform(-.3,.3))
# brezza tra le foglie, lentissima
w=np.stack([np.fft.irfft(np.fft.rfft(rng.normal(size=n))*(lambda f:np.exp(-((np.log(np.maximum(f,1))-np.log(900))/.95)**2))(np.fft.rfftfreq(n,1/SR)),n) for _ in(0,1)],1);w/=w.std();ph=2*pi*np.arange(n)/n
buf['air']+=w*(.55+.25*np.sin(4*ph+.3)+.15*np.sin(7*ph+1))[:,None]*.011
t=t_(1.3);ir=np.stack([flt(rng.normal(size=len(t)),4500,'low') for _ in(0,1)],1)*np.exp(-t/.26)[:,None]*np.minimum(1,t/.006)[:,None];ir/=np.sqrt((ir**2).sum(0))
def rev(b): return np.stack([np.fft.irfft(np.fft.rfft(b[:,c])*np.fft.rfft(ir[:,c],n),n) for c in(0,1)],1)
dry=buf['glass']+buf['wood']+buf['roll'];X=dry+buf['air']+.16*rev(buf['glass']+buf['wood'])+.05*rev(buf['roll'])
F=np.fft.rfftfreq(n,1/SR);X=np.fft.irfft(np.fft.rfft(X,axis=0)*(F/(F+45))[:,None],n,axis=0)
X*=.60/np.percentile(np.abs(X),99.9);a=np.abs(X);X=np.where(a>.55,np.sign(X)*(.55+.25*np.tanh((a-.55)/.25)),X)
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((X*32767).astype('<i2').tobytes());o.close()
db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1);print({k:db(b) for k,b in buf.items()});print([db(X[i*2*SR:(i+1)*2*SR]) for i in range(15)])

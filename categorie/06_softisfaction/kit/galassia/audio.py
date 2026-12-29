import wave
from film import *
from scipy.signal import butter,sosfilt
SR=48000;n=NF*800;pi=np.pi;rng=np.random.default_rng(3)
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x);t_=lambda d:np.arange(int(d*SR))/SR;hz=lambda m:440*2**((m-69)/12)
B=np.zeros((n,2));N_=np.zeros((n,2))
def add(D,T,x,g,pan=0):   # cio che supera la fine rientra all'inizio
    a=(np.clip(pan,-1,1)+1)*pi/4;i=(int(T*SR)+np.arange(len(x)))%n;np.add.at(D[:,0],i,x*g*np.cos(a)*1.41);np.add.at(D[:,1],i,x*g*np.sin(a)*1.41)
def plop(m,v=1):   # goccia vera: bolla che risale di tono, poi coda intonata come una ciotola
    t=t_(2.4);f=hz(m);d=.045;fr=f*(1+.9*np.exp(-((t-.09)/.05)**2)*0+.75*np.clip((t-.02)/.09,0,1)*np.exp(-t/.10));x=np.sin(2*pi*np.cumsum(fr)/SR)*np.exp(-t/.085)*np.minimum(1,t/.003);y=np.sin(2*pi*f*t)*np.exp(-t/.75)*.34*np.minimum(1,t/.02)+np.sin(2*pi*2.76*f*t)*np.exp(-t/.28)*.09*np.minimum(1,t/.01);c=flt(rng.normal(size=len(t)),[1500,7000],'band')*np.exp(-t/.007)*.30*v;return x+y+c
def tin(f,d=.10): t=t_(d*6);x=np.sin(2*pi*f*t)*np.exp(-t/d)+.35*np.sin(2*pi*2.71*f*t)*np.exp(-t/d*2.4);x[:24]*=np.linspace(0,1,24);x[-200:]*=np.linspace(1,0,200);return x
ME=[50,57,62,66,69,74,64,71,78,73,76]
SC=[74,78,81,83,86,88,90,93,95,98,100,102,105]
for (tj,x,y,c,rf),m in zip(DR,ME):
    p=np.clip(x/500,-.7,.7);add(B,tj,plop(m+(12 if m<55 else 0)),.40*(rf/200),p)
    if m<60: add(B,tj+.01,plop(m,.2),.16,0)
    for i in range(26): u=rng.exponential(.28)+.05;add(B,tj+u,tin(hz(rng.choice(SC)+12*(rng.random()<.3)),rng.uniform(.05,.22)),rng.uniform(.006,.022)*np.exp(-u/.9),np.clip(p+rng.normal()*.4,-1,1))
# lustrini che scintillano: piu fitti quando il vortice gira
T=0.
while T<END:
    r=5+20*float(sm((T-3)/4))*(1-.6*float(sm((T-TD-1.4)/1.)));T+=rng.exponential(1/r);add(B,T,tin(hz(rng.choice(SC)+12*(rng.random()<.35)),rng.uniform(.05,.25)),rng.uniform(.006,.024)*(1+1.3*float(sm((T-5)/2))),rng.uniform(-.9,.9))
ts=np.arange(n)/SR
# acqua che gira
def band(a,b): x=flt(rng.normal(size=n+SR),[a,b],'band');x=x/x.std();k=np.linspace(0,1,SR);x[:SR]=x[:SR]*np.sqrt(k)+x[n:n+SR]*np.sqrt(1-k);return x[:n]
sw=sm((ts-2.6)/3.5)*(1-sm((ts-END+1.0)/1.0));lf=.7+.3*np.sin(2*pi*ts*.47+1)*np.sin(2*pi*ts*.19)
for c_ in(0,1): N_[:,c_]+=(band(180,700)*.030*lf+band(700,2200)*.010*(1.4-lf))*(.2+1.35*sw)
# la ciotola canta mentre il liquido gira: strofinio intonato, una nota ogni giro
for i,(T0_,m) in enumerate([(5.2,50),(6.5,57),(7.8,62),(9.0,54),(10.2,57)]):
    d=3.2;t=t_(d);f=hz(m+12);e=np.sin(pi*t/d)**1.5*(1+.18*np.sin(2*pi*5.1*t));add(B,T0_,(np.sin(2*pi*f*t)+.35*np.sin(2*pi*2.01*f*t+.4)+.10*np.sin(2*pi*3.02*f*t))*e,.085,(-1)**i*.35)
# tuffo: aria che cresce e si spegne dopo il riaggancio
z=np.where(ts>TD-.3,sm((ts-TD)/2.6)**1.4,(1-sm(ts/.75))*(ts<.75))
for c_ in(0,1): N_[:,c_]+=band(250,1500)*.050*z+band(1500,6000)*.017*z**2
for i,m in enumerate([62,66,69,74,78,81,86,90,93,98]): add(B,TD+.5+i*.19,tin(hz(m),.35),.030+.004*i,(-1)**i*.5)
t=t_(3.);ir=np.stack([flt(rng.normal(size=len(t)),5200,'low') for _ in(0,1)],1)*np.exp(-t/.62)[:,None]*np.minimum(1,t/.01)[:,None];ir/=np.sqrt((ir**2).sum(0))
def wet(b_): return np.fft.irfft(np.fft.rfft(b_,axis=0)*np.fft.rfft(ir,n,axis=0),n,axis=0)
X=B+N_+.42*wet(B);X=flt(np.r_[X[-SR:],X].T,38,'high').T[SR:];X*=.46/np.percentile(np.abs(X),99.6);a=np.abs(X);X=np.where(a>.55,np.sign(X)*(.55+.28*np.tanh((a-.55)/.28)),X)
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((X*32767).astype('<i2').tobytes());o.close()

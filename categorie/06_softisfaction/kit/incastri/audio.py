import wave
from film import *
from scipy.signal import butter,sosfilt
SR=48000;n=NF*800;rng=np.random.default_rng(4)
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x);t_=lambda d:np.arange(int(d*SR))/SR;hz=lambda m:440*2**((m-69)/12)
B=np.zeros((n,2));N_=np.zeros((n,2))
def add(D,T,x,g,pan=0):
    a=(np.clip(pan,-1,1)+1)*pi/4;i=(int(round(T*SR))+np.arange(len(x)))%n;np.add.at(D[:,0],i,x*g*np.cos(a)*1.41);np.add.at(D[:,1],i,x*g*np.sin(a)*1.41)
def noise(d,a,b): x=flt(rng.normal(size=int(d*SR)),[a,b],'band');return x/x.std()
def clack(v=1):   # metallo che batte sul fondo, corpo di pietra
    t=t_(.5);q=rng.uniform(.95,1.05);x=np.sin(2*pi*118*q*t)*np.exp(-t/.040)*1.0+np.sin(2*pi*232*q*t)*np.exp(-t/.026)*.7+np.sin(2*pi*611*q*t)*np.exp(-t/.013)*.45+noise(.5,1400,7500)*np.exp(-t/.0035)*.42*v;x[:12]*=np.linspace(0,1,12);return x
def ring(m,v=1): # il pezzo risuona: nota pulita di metallo smorzato
    f=hz(m);t=t_(1.7);x=np.sin(2*pi*f*t)*np.exp(-t/.33)+.35*np.sin(2*pi*2.756*f*t)*np.exp(-t/.11)+.16*np.sin(2*pi*5.40*f*t)*np.exp(-t/.045);x[:40]*=np.linspace(0,1,40);x[-2000:]*=np.linspace(1,0,2000);return x*v
def air(d,a=500,b=3500): t=t_(d);return noise(d,a,b)[:len(t)]*np.sin(pi*np.clip(t/d,0,1))**1.5
def scrape(d): t=t_(d);g=np.abs(noise(d,40,160)[:len(t)]);return noise(d,900,5200)[:len(t)]*(t/d)**.6*(1-(t/d)**14)*(.5+.5*g)
MEL=[60,64,67,69,72,74,76,79,81,84,86,88,91,93,96]   # sale a ogni incastro
for (k,t0,mode,sd),m in zip(SQ,MEL):
    p=CC(k)[0]/4;d=T_IN[mode];v=rng.uniform(.88,1.08)
    if mode=='sink':
        t=t_(d);h=noise(d,900,6500)[:len(t)]*np.minimum(1,t/.08)*np.clip((d-t)/.12,0,1)*(.55+.45*(t/d));add(N_,t0,h,.040,p);add(N_,t0-.005,clack(.5),.16,p);T=t0+d
        add(B,T,clack(1.1),.50,p);add(B,T,np.sin(2*pi*(70*t_(.5)-22*t_(.5)**2))*np.exp(-t_(.5)/.12),.5,0)
        for j,q in enumerate((60,67,72,76,79,84)): add(B,T+.012*j,ring(q),.15,(j-2.5)*.2)
        continue
    add(N_,t0-.004,clack(.8),.13*v,p)                     # sfiora l'imbocco
    add(N_,t0+.0,air(d*1.2,300,2400),.050*v,p)            # aria spinta fuori
    T=t0+d*.80;add(B,T,clack(),.44*v,p);add(B,T,ring(m),.20*v,p);add(B,T+.004,ring(m+12,.5),.05*v,-p)
    if mode=='slide': add(N_,t0-1.03,scrape(1.03),.055,p)
    if mode in('flip','spin'): add(N_,t0-.75,air(.75,400,2600),.030,p)
    if mode=='drop': add(N_,t0-.42,air(.44,300,1800),.030,p)
# il piatto si sfila, i pezzi cadono a cascata
def steel(d): t=t_(d);g=np.abs(noise(d,25,90)[:len(t)]);return (noise(d,1200,6800)[:len(t)]*(.45+.55*g)+.5*noise(d,260,520)[:len(t)])*np.sin(pi*np.clip(t/d,0,1))**.6
add(N_,TP,steel(TPD),.070,0);add(N_,TB,steel(TBD)[::-1],.070,0);add(B,TB+TBD*.93,clack(1.2),.55,0);add(B,TB+TBD*.93,ring(48),.16,0)
for k in range(NC):
    T=TF[k]+.29;p=CC(k)[0]/4;add(B,T,clack(.5),.26*rng.uniform(.8,1.1),p);add(B,T,ring(MEL[14-(k//3)*3-(k%3)]-12),.11,p);add(B,T+rng.uniform(.06,.11),clack(.4),.09,p)
r=np.stack([noise(NF/60+.1,250,1800)[:n] for _ in(0,1)],1)*.0022
t=t_(1.6);ir=np.stack([flt(rng.normal(size=len(t)),5000,'low') for _ in(0,1)],1)*np.exp(-t/.26)[:,None]*np.minimum(1,t/.006)[:,None];ir/=np.sqrt((ir**2).sum(0))
def wet(b_): return np.fft.irfft(np.fft.rfft(b_,axis=0)*np.fft.rfft(ir,n,axis=0),n,axis=0)
X=B+N_+r+.26*wet(B)+.12*wet(N_);X=flt(np.r_[X[-SR:],X].T,38,'high').T[SR:];X*=.54/np.percentile(np.abs(X),99.5);a=np.abs(X);X=np.where(a>.55,np.sign(X)*(.55+.28*np.tanh((a-.55)/.28)),X)
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((X*32767).astype('<i2').tobytes());o.close()

import wave
from film import *
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;n=NF*800;pi=np.pi;rng=np.random.default_rng(3)
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x);t_=lambda d:np.arange(int(d*SR))/SR;hz=lambda m:440*2**((m-69)/12)
B=np.zeros((n,2));N_=np.zeros((n,2))
def add(D,T,x,g,pan=0):   # cio che supera la fine rientra all'inizio: il suono si riattacca
    a=(np.clip(pan,-1,1)+1)*pi/4;i=(int(T*SR)+np.arange(len(x)))%n;np.add.at(D[:,0],i,x*g*np.cos(a)*1.41);np.add.at(D[:,1],i,x*g*np.sin(a)*1.41)
def kal(m,v=1):   # kalimba di legno
    f=hz(m);t=t_(2.2);x=np.sin(2*pi*f*t)*np.exp(-t/.55)+.16*v*np.sin(2*pi*5.4*f*t)*np.exp(-t/.05)+.12*np.sin(2*pi*2*f*t+.3)*np.exp(-t/.35)+flt(rng.normal(size=len(t)),[500,2400],'band')*np.exp(-t/.006)*.35*v
    x[:40]*=np.linspace(0,1,40);x[-4000:]*=np.linspace(1,0,4000);return x
# fruscio: segue la velocita e la curva della sfera
fr=np.arange(NF+1);P=np.array([pos(i/60) or (4,0) for i in fr],float);on=np.array([pos(i/60) is not None and i/60>T0 for i in fr])*1.;vv=np.r_[0,np.hypot(*np.diff(P,axis=0).T)]*60*on;vv=np.minimum(vv,3.2)/V
ang=np.unwrap(np.arctan2(*np.gradient(P,axis=0).T[::-1]));cu=np.abs(np.gradient(ang))*60*on;cu=np.clip(cv2.GaussianBlur(cu[:,None],(1,9),0)[:,0]/9,0,1);cu[np.array(fr)/60<T1+.2]=0
ts=np.arange(n)/SR*60;env=np.interp(ts,fr,vv*(.62+.55*cu));pan=np.interp(ts,fr,np.clip(P[:,0]/3,-1,1)*on)
w=rng.normal(size=n);gr=np.abs(flt(rng.normal(size=n),260,'low'));gr/=gr.mean();h=flt(w,[1500,7200],'band');h/=h.std();l=flt(rng.normal(size=n),[160,620],'band');l/=l.std();s=(h*(.55+.45*gr)*.050+l*.020)*env
for c_,g in((0,np.cos((pan+1)*pi/4)),(1,np.sin((pan+1)*pi/4))): N_[:,c_]+=s*g*1.35
# caduta
t=t_(.6);add(N_,T0,np.sin(2*pi*(88*t-38*t*t))*np.exp(-t/.09)+.5*flt(rng.normal(size=len(t)),[200,1500],'band')*np.exp(-t/.05),.34);x=flt(rng.normal(size=len(t)),[2500,8500],'band');x/=x.std();add(N_,T0+.02,x*np.exp(-t/.16)*np.minimum(1,t/.01),.055)
# note: una per petalo, accordi che salgono
CH=[(50,57,62,66,69,74),(47,54,59,62,66,71),(55,62,67,71,74,79),(57,64,69,73,76,81)]
ph=NP*th+1.5*b;k=np.arange(int(ph[0]/(2*pi))+1,int(ph[-1]/(2*pi))+1);sa=np.interp(k*2*pi,ph,S[:len(ph)]);tt=T1+ACC/2+sa/V;last=-9;q=0
def when(s_): u=T1+(ACC/2+s_/V);return u if s_>V*ACC/2 else T1+np.sqrt(2*ACC*s_/V)
PT=[0,2,4,3,5,4,2,3]
for s_ in sa:
    T=when(s_)
    if T-last<.36: continue
    last=T;c_=CH[int((T-T1)/2.75)%4];m=c_[PT[q%8]]+12;p=np.interp(s_,S,PX)/3;add(B,T,kal(m),.20,p);add(B,T+.31,kal(m,.3),.045,-p)
    if q%8 in(0,4): add(B,T,kal(c_[0],.4),.15,0)
    q+=1
print('note',q)
for i,m in enumerate([62,66,69,74,78,81,86]): add(B,TS+.5+i*.09,kal(m),.17,(i-3)*.25)
t=t_(3.6)
for m in(38,50,57,62,66): add(B,TS+1.2,np.sin(2*pi*hz(m)*t)*np.exp(-t/1.2)*np.minimum(1,t/.05),.075,(m-52)/30)
# rastrello
d=TR1-TR0;t=t_(d+.1);x=flt(rng.normal(size=len(t)),[700,5200],'band');x/=x.std();g2=np.abs(flt(rng.normal(size=len(t)),70,'low'));g2/=g2.mean();e=np.sin(np.clip(t/d,0,1)*pi)**.6;y=flt(rng.normal(size=len(t)),[120,480],'band');y/=y.std();add(N_,TR0,(x*(.5+.5*g2)*.075+y*.03)*e,1)
r=np.stack([flt(rng.normal(size=n),[250,1800],'band') for _ in(0,1)],1);r=r/r.std()*.003
t=t_(2.6);ir=np.stack([flt(rng.normal(size=len(t)),4800,'low') for _ in(0,1)],1)*np.exp(-t/.55)[:,None]*np.minimum(1,t/.01)[:,None];ir/=np.sqrt((ir**2).sum(0))
def wet(b_): f=np.fft.rfft(b_,axis=0)*np.fft.rfft(ir,n,axis=0);return np.fft.irfft(f,n,axis=0)
X=B+N_+r+.32*wet(B)+.08*wet(N_);X=flt(np.r_[X[-SR:],X].T,35,'high').T[SR:];X*=.42/np.percentile(np.abs(X),99.7);a=np.abs(X);X=np.where(a>.55,np.sign(X)*(.55+.28*np.tanh((a-.55)/.28)),X)
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((X*32767).astype('<i2').tobytes());o.close()

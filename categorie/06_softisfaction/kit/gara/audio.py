import numpy as np,wave,json
from scipy.signal import butter,sosfilt
from race import *
J=json.load(open('job.json'));T_=course() if J['course']=='mano' else gen(int(J['course']));SR=48000;NF=J['frames'];n=NF*800;rng=np.random.default_rng(J.get('seed',1));pi=np.pi
A=np.fromfile('pos.bin','f4').reshape(-1,3,8)[:NF];A=np.concatenate([A,np.repeat(A[-1:],max(0,NF-len(A)),0)]);A[len(A)-1,:,7]=0;E=np.fromfile('ev.bin','f4').reshape(-1,6);E=E[(E[:,0]>=0)&(E[:,0]<NF/60)]
flt=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x);t_=lambda d:np.arange(int(d*SR))/SR
B={k:np.zeros((n+3*SR,2)) for k in('hit','tone','roll')}
def add(k,T,x,g,pan=0):
    a=(np.clip(pan,-1,1)+1)*pi/4;i=int(T*SR);e=min(len(x),len(B[k])-i);B[k][i:i+e,0]+=x[:e]*g*np.cos(a)*1.41;B[k][i:i+e,1]+=x[:e]*g*np.sin(a)*1.41
def modes(fs,ds,gs,d):
    t=t_(d);x=sum(g*np.sin(2*pi*f*t+rng.uniform(0,6))*np.exp(-t/q) for f,q,g in zip(fs,ds,gs));x[:24]*=np.linspace(0,1,24);x[-200:]*=np.linspace(1,0,200);return x
def noise(l,h): x=flt(rng.normal(size=n),[l,h],'band');return x/x.std()
hz=lambda m:440*2**((m-69)/12);S=[57,60,62,64,67,69,72,74,76,79]
pegs=np.array([(p[1],p[2]) for p in T_.P if p[0]=='c']+[(99,99)]);tun=[p for p in T_.P if p[0]=='t']
def intun(P):
    o=np.zeros(P.shape[:-1])
    for p in tun: u=(P[...,0]-p[1])*np.cos(p[3])+(P[...,1]-p[2])*np.sin(p[3]);v=np.abs(-(P[...,0]-p[1])*np.sin(p[3])+(P[...,1]-p[2])*np.cos(p[3]));o=np.maximum(o,(np.abs(u)<p[4])*(v<.4))
    return o
fx=np.arange(NF)/60;tt=np.arange(n)/SR;ker=np.ones(5)/5;wood=sum(noise(*q)*g for q,g in(((150,420),1.),((420,900),.7),((900,2600),.28)));tube=sum(flt(noise(150,2600),[f*.93,f*1.07],'band')*g for f,g in((270,3.),(560,2.2),(930,1.2)));wood/=wood.std();tube/=tube.std();q=intun(A[...,:3])
for m in range(3):
    v=np.convolve(A[:,m,7],ker,'same');vy=np.convolve(np.abs(np.gradient(np.gradient(A[:,m,1])))*3600,ker,'same');ro=np.clip(1-(vy>6),0,1);ro=np.convolve(ro,ker,'same')
    e=np.interp(tt,fx,v*ro);k=np.interp(tt,fx,np.convolve(q[:,m],np.ones(9)/9,'same'));pan=np.interp(tt,fx,np.clip(A[:,m,0]/2.8,-.8,.8));a=(pan+1)*pi/4;x=(np.roll(wood,m*77777)*(1-k)*.030+np.roll(tube,m*55555)*k*.040)*(e/3)**1.4;B['roll'][:n,0]+=x*np.cos(a)*1.41;B['roll'][:n,1]+=x*np.sin(a)*1.41
for T,ty,i,x,y,v in E:
    pan=x/2.6
    if ty in(1,2):
        d=np.hypot(pegs[:,0]-x,pegs[:,1]-y);j=d.argmin()
        if d[j]<R_+.10:    # chiodo: nota di kalimba, piu acuta a destra
            f=hz(S[int(np.clip(np.interp(pegs[j,0],[-1.3,1.3],[0,9.49]),0,9))]+12);add('tone',T,modes([f,2*f,5.4*f],[.30,.10,.02],[1,.2,.2],1.2),.13*min(1,v/2)**.6,pan)
        f=rng.uniform(.94,1.06)*(300 if ty==1 else 380);add('hit',T,modes([f,f*2.4,f*4.2],[.05,.025,.011],[1,.55,.35],.28),.30*min(1,v/3.2)**.8,pan)
    elif ty==3:
        f=2900*rng.uniform(.95,1.05);add('hit',T,modes([f,f*1.72,f*2.61],[.026,.013,.007],[1,.5,.28],.15),.17*min(1,v/2.2)**.7,pan)
    elif ty==9:
        for k,m_ in enumerate((60,64,67,72) if v==1 else ((62,69) if v==2 else (57,64))): add('tone',T+.05+k*.07,modes([hz(m_+12),2*hz(m_+12),5.4*hz(m_+12)],[.6,.2,.03],[1,.2,.15],2.2),.17 if v==1 else .08,(k-1.5)*.3)
G=J['gate']   # tre tocchi prima della partenza
for k in range(3):
  if G-2.4+.8*k>.05: add('tone',G-2.4+.8*k,modes([hz(69),2*hz(69),5.4*hz(69)],[.22,.08,.02],[1,.2,.2],.9),.10)
add('hit',max(G-.05,0),modes([520,1300,2700],[.05,.03,.012],[1,.7,.5],.3),.25);add('tone',G,modes([hz(76),2*hz(76),5.4*hz(76)],[.4,.12,.02],[1,.2,.2],1.4),.13)
w=np.stack([noise(300,2400) for _ in(0,1)],1);air=w*(.55+.3*np.sin(2*pi*tt/7+1))[:,None]*.006
t=t_(1.4);ir=np.stack([flt(rng.normal(size=len(t)),4500,'low') for _ in(0,1)],1)*np.exp(-t/.28)[:,None]*np.minimum(1,t/.006)[:,None];ir/=np.sqrt((ir**2).sum(0))
from scipy.signal import fftconvolve
wet=lambda b:np.stack([fftconvolve(b[:,c],ir[:,c])[:n] for c in(0,1)],1)
X=(B['hit']+B['tone']+B['roll'])[:n]+air+.16*wet(B['hit'])+.30*wet(B['tone'])+.05*wet(B['roll']);X=flt(X.T,45,'high').T
from numpy import tanh
X*=.60/np.percentile(np.abs(X),99.9);a=np.abs(X);X=np.where(a>.55,np.sign(X)*(.55+.25*tanh((a-.55)/.25)),X);X[:200]*=np.linspace(0,1,200)[:,None];X[-24000:]*=np.linspace(1,0,24000)[:,None]
o=wave.open('a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((X*32767).astype('<i2').tobytes());o.close()
db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1);print({k:db(b) for k,b in B.items()})

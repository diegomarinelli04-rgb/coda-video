import sys;sys.path.insert(0,'../cerchio_base');from suoni import *
E=np.fromfile('ev.bin','f4').reshape(-1,5);M=np.fromfile('meta.bin','f4').reshape(-1,12);D=len(M)/60;setup(D);nn=lambda T:M[min(int(T*60),len(M)-1),1]
def corda(f,g=1.):   # filo d'acciaio pizzicato
    t=t_(.9);x=sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(3.2+1.9*k))/k**1.15 for k in range(1,9));return fade(x*np.minimum(1,t/.0015))*g
def clac():
    t=t_(.6);x=np.sin(2*np.pi*(96*t+1.1*(1-np.exp(-t/.014))))*np.exp(-t/.07)*1.1
    for r,a,q in((1,.5,.10),(1.61,.36,.08),(2.42,.28,.06),(3.9,.18,.04),(5.6,.10,.025)): x+=a*np.sin(2*np.pi*430*r*t+r)*np.exp(-t/q)*.55
    return fade(x+noise(.6,1200,7000)*np.exp(-t/.004)*.22)
def soffio(d,up): t=t_(d);u=t/d;return fade(noise(d,500,2600)*(u**2.4 if up else np.sin(np.pi*u)**2)*np.clip((1-u)/.05,0,1),300,600)
def molla(d): t=t_(d);f=210+130*t/d;return fade(np.sin(2*np.pi*np.cumsum(f*(1+.02*np.sin(2*np.pi*31*t)))/SR)*np.sin(np.pi*t/d)**1.5*.4+noise(d,1500,5000)*np.sin(np.pi*t/d)**2*.10)
CO=[[corda(nt(k+2*h,146.8)) for k in range(8)] for h in(0,1)]
goc=lambda f:modes(f,[(1,1,.050),(2.02,.30,.028),(3.1,.10,.012)],.24)   # goccia di metallo che rimbalza
GO=[goc(nt(k,233)) for k in range(18)];ix=lambda r,a,b:int(np.clip(np.interp(np.log(r),[np.log(14),np.log(128)],[a,b])+rng.integers(-1,2),0,17))
for T,ty,x,r,v in E:
    ty=int(ty);h=int(r) if ty in(3,4,5,6) else 0;p=(-.35,.35)[h]
    if ty==3: add(1,T+.05,soffio(.40,1),.13,p)
    if ty==4:
        add(1,T-.003,clac(),.42,p);k=1.0 if v>0 else .55
        for j in range(8): add(1,T+.002+.011*(j if h==0 else 7-j)+rng.uniform(0,.003),CO[h][j],.105*k*rng.uniform(.8,1.1),p+(j-3.5)*.05)
    if ty==5: add(1,T,molla(.55),.075,p);add(1,T,soffio(.5,0),.05,p)
last=-1
for T,_,x,r,n in E[E[:,1]==2]:
    if T-last<.018: continue
    last=T;den=1/(1+n/70)**.45;f=float(np.interp(np.log(r),[np.log(14),np.log(128)],[620,170]))*rng.uniform(.95,1.06)
    for j in range(3 if r>40 else 1): add(0,T+.028*j+rng.uniform(0,.008),plop(f*(1+.18*j)),.50*den*(1-.2*j),pan(x))
    add(0,T+.02,GO[int(np.clip(2+np.log2(max(n,1))*1.5+rng.integers(0,3),0,17))],.20*den,pan(x))
for ty in(0,1):
    e=E[E[:,1]==ty];s=(e[:,0]/.03).astype(int)
    for u in np.unique(s):
        q=e[s==u];q=q[np.argsort(-q[:,4]*q[:,3])][:2]
        for T,_,x,r,v in q:
            g=min(v/480,1)**.8/(1+nn(T)/50)**.5;add(0,T+rng.uniform(0,.008),GO[ix(r,14,2)] if ty==0 else GO[max(0,ix(r,12,1)-2)],(.22 if ty==0 else .30)*g,pan(x))
# fusione: ogni contatto e' un sorso, sempre piu' grave
last=-1
for T,_,x,r,R in E[E[:,1]==9]:
    if T-last<.022: continue
    last=T;add(2,T,plop(float(np.interp(np.log(R),[np.log(16),np.log(128)],[640,150]))*rng.uniform(.93,1.07),.35),.10+.26*min(1,(r/45)),pan(x))
T8,T9=[float(E[E[:,1]==k][0,0]) for k in(8,10)];d=T9-T8+.1;t=t_(d);add(2,T8,fade(noise(d,220,1400)*(t/d)**1.5*np.clip((d-t)/.12,0,1)),.06)
t=t_(1.);p=2*np.pi*np.cumsum(84+70*np.exp(-t/.05)+12*np.sin(2*np.pi*5.2*t)*np.exp(-t/.22))/SR;add(2,T9-.05,fade(np.sin(p)*np.exp(-t/.22)*np.minimum(1,t/.004)),.75)
for j,k in enumerate((5,7,9,10)): add(2,T9+.05*j,GO[k],.13,(-.4,.4,-.2,.2)[j])
master(True)

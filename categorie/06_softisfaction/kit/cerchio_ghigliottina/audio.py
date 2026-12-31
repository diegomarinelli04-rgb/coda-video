import sys;sys.path.insert(0,'../cerchio_base');from suoni import *
E=np.fromfile('ev.bin','f4').reshape(-1,5);M=np.fromfile('meta.bin','f4').reshape(-1,12);N1=len(M);ZO=78;D=(N1+ZO)/60;setup(D);E=E[E[:,0]<N1/60];nn=lambda T:M[min(int(T*60),N1-1),1]
def scatto(): t=t_(.12);return fade(modes(1900,[(1,.5,.010),(1.7,.35,.007),(2.9,.2,.004)],.12)+noise(.12,2500,9000)*np.exp(-t/.0025)*.18)
def fischio(d=.36): t=t_(d);u=t/d;x=noise(d,700,3200);return fade(x*u**2.6*np.clip((1-u)/.03,0,1)+.25*np.sin(2*np.pi*np.cumsum(260+520*u*u)/SR)*u**3,300,200)
def botta(v=1.):   # ceppo di legno, poi l'acciaio che canta
    t=t_(1.3);x=np.sin(2*np.pi*(54*t+1.7*(1-np.exp(-t/.022))))*np.exp(-t/.12)*1.35+np.sin(2*np.pi*141*t)*np.exp(-t/.05)*.45+noise(1.3,180,900)*np.exp(-t/.022)*.30+noise(1.3,1500,6500)*np.exp(-t/.004)*.22
    f=rng.uniform(.97,1.03)
    for r,a,q in((1,.13,.42),(1.59,.10,.33),(2.71,.075,.24),(4.13,.045,.15),(5.9,.025,.09)): x+=a*np.sin(2*np.pi*612*f*r*t+r)*np.exp(-t/q)
    return fade(x*v,40,4000)
def taglio(f):     # vetro che si apre: schiocco netto e nota chiara
    t=t_(.30);return fade(vetro(f*1.5,1.5)*.6+vetro(f*2.27,1.1)*.35+noise(.30,3500,11000)*np.exp(-t/.007)*.20)
def cricchetto(d):
    x=np.zeros(int((d+.1)*SR));n=int(d*17)
    for j in range(n):
        i=int((.03+d*(j+.5)/n*.94+rng.uniform(-.004,.004))*SR);c=modes(1250*rng.uniform(.94,1.06),[(1,.5,.006),(1.9,.3,.004)],.04)*(.6+.4*np.sin(np.pi*j/n));x[i:i+len(c)]+=c
    t=t_(d+.1);return x+noise(d+.1,220,900)[:len(x)]*np.sin(np.pi*np.clip(t/d,0,1))[:len(x)]*.05
VE=[vetro(nt(k,392)) for k in range(18)];XP=(-.42,0,.42)
ix=lambda r,a,b:int(np.clip(np.interp(np.log(r),[np.log(23),np.log(90)],[a,b])+rng.integers(-1,2),0,17))
S5=E[E[:,1]==6]
for T,ty,x,r,v in E:
    ty=int(ty);h=int(r) if ty in(3,4,5,6) else 0;p=XP[h]
    if ty==3: add(1,T,scatto(),.20,p);add(1,T+.09,fischio(),.10,p)
    if ty==4: add(1,T-.003,botta(),.46,p)
    if ty==5:
        nx=S5[(S5[:,2]==x)&(S5[:,0]>T),0];d=float(np.clip((nx[0] if len(nx) else T+.6)-T,.35,1.1));add(1,T,cricchetto(d),.11,p)
last=-1
for T,_,x,r,n in E[E[:,1]==2]:
    if T-last<.012: continue
    last=T;den=1/(1+n/60)**.36;f=nt(ix(r,12,2),392);add(0,T,taglio(f),.62*den,pan(x));add(0,T+.045,VE[ix(r,13,4)],.22*den,pan(x)-.2);add(0,T+.06,VE[ix(r,14,5)],.18*den,pan(x)+.2)
for ty in(0,1,8):
    e=E[E[:,1]==ty];s=(e[:,0]/.03).astype(int)
    for u in np.unique(s):
        q=e[s==u];q=q[np.argsort(-q[:,4]*q[:,3])][:2]
        for T,_,x,r,v in q:
            g=min(v/420,1)**.8/(1+nn(T)/45)**.5
            if ty==0: add(0,T+rng.uniform(0,.008),VE[ix(r,14,3)],.34*g,pan(x))
            elif ty==1: add(0,T,modes(nt(max(0,ix(r,9,0)-1),392)*.75,[(1,1,.05),(1.52,.5,.03),(2.9,.25,.015)],.3),.32*g,pan(x))
            else: add(0,T,modes(980,[(1,.6,.11),(1.59,.4,.08),(2.7,.25,.05)],.5),.20*g,pan(x))
# si entra nella biglia: aria che si apre, poi una nota di vetro che resta e si ritrova all'inizio
T0=N1/60;d=ZO/60;t=t_(d);u=t/d;add(2,T0,fade(noise(d,180,1100)*np.sin(np.pi*np.clip(u,0,1))**1.4*(.4+u),2000,3000),.085)
for j,k in enumerate((3,5,8,10)): add(2,T0+.10+.16*j,modes(nt(k,392),[(1,1,.5),(2.01,.25,.3),(3.02,.10,.18)],1.6),.075,(-.4,.3,-.1,.4)[j])
master(True)

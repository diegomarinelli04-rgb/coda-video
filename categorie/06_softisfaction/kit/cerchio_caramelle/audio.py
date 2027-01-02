import sys;sys.path.insert(0,'../cerchio_base');from suoni import *
E=np.fromfile('ev.bin','f4').reshape(-1,5);M=np.fromfile('meta.bin','f4').reshape(-1,16);D=len(M)/60;setup(D);nn=lambda T:M[min(int(T*60),len(M)-1),1]
def tic(f):      # caramella dura contro caramella dura: vetro di zucchero, secco e chiaro
    return modes(f,[(1,.8,.040),(2.41,.45,.022),(4.1,.25,.012),(6.9,.12,.006)],.22)
def crac(f,w=1.):   # zucchero che si spezza
    t=t_(.34);x=noise(.34,2200,9500)*np.exp(-t/.006)*.50+noise(.34,700,2600)*np.exp(-t/.016)*.34+np.sin(2*np.pi*(f*t+.35*f*.02*(1-np.exp(-t/.02))))*np.exp(-t/.030)*.7
    for _ in range(int(7*w)):
        i=int(rng.exponential(.035)*SR);u=np.arange(1400)/SR
        if i<len(x)-1500: x[i:i+1400]+=rng.uniform(.08,.30)*np.sin(2*np.pi*rng.uniform(2600,7200)*u)*np.exp(-u/.004)
    return fade(x,20,900)
def snip(f):     # scivolata dell'acciaio, poi le lame che si toccano
    t=t_(.40);x=noise(.40,3200,9000)*np.exp(-((t-.070)/.034)**2)*.28;q=int(.110*SR);u=t[:len(t)-q]
    for m,a,d in((1,.50,.060),(1.52,.34,.040),(2.31,.22,.025),(3.4,.12,.013)): x[q:]+=a*np.sin(2*np.pi*f*m*u+m)*np.exp(-u/d)
    x[q:]+=noise(len(u)/SR+.001,1200,6000)[:len(u)]*np.exp(-u/.004)*.30+.55*np.sin(2*np.pi*165*u)*np.exp(-u/.02);return fade(x,40,1500)
def apre(d=.36): t=t_(d);u=t/d;return fade(noise(d,2600,7000)*np.sin(np.pi*u)**2*.4*(1+.5*np.sin(2*np.pi*58*t)))
def elastico(f,w=1.):   # elastico pizzicato: nota che cala e vibra
    t=t_(.60);p=2*np.pi*np.cumsum(f*(1+.35*np.exp(-t/.030))*(1+.035*np.sin(2*np.pi*19*t)*np.exp(-t/.15)))/SR;return fade((np.sin(p)+.42*np.sin(2*p+.5)*np.exp(-t/.08)+.20*np.sin(3*p)*np.exp(-t/.04))*np.exp(-t/(.13*w))*np.minimum(1,t/.002),20,2500)
SN=[snip(f) for f in(1480,1660,1865,2093)];TI=[tic(nt(k,523)) for k in range(18)];ix=lambda r,a,b:int(np.clip(np.interp(np.log(r),[np.log(16),np.log(78)],[a,b])+rng.integers(-1,2),0,17));XP=(-.4,.4,.4,-.4)
TR=float(E[E[:,1]==8][0,0]);TS=float(E[E[:,1]==9][0,0]);TN=float(E[E[:,1]==10][0,0]);TE=float(E[E[:,1]==12][0,0])
for T,ty,x,r,v in E:
    ty=int(ty)
    if ty==3: add(1,T,SN[int(r)],.30/(1+nn(T)/260)**.5,XP[int(r)])
    if ty==4: add(1,T,apre(),.055/(1+nn(T)/120)**.5,XP[int(r)])
last=-1
for T,_,x,r,n in E[E[:,1]==2]:
    if T-last<.014: continue
    last=T;den=1/(1+n/60)**.36;f=float(np.interp(np.log(r),[np.log(16),np.log(78)],[620,210]))*rng.uniform(.94,1.06)
    add(0,T,crac(f,min(1,r/40)),.60*den,pan(x));add(0,T+.02,TI[ix(r,13,3)],.24*den,pan(x)-.15);add(0,T+.07,TI[ix(r,15,5)],.17*den,pan(x)+.15)
for ty in(0,1,5):
    e=E[(E[:,1]==ty)&(E[:,0]<TS)];s=(e[:,0]/.028).astype(int)
    for u in np.unique(s):
        q=e[s==u];q=q[np.argsort(-q[:,4]*q[:,3])][:2]
        for T,_,x,r,v in q:
            g=min(v/650,1)**.8/(1+nn(T)/45)**.5
            if ty==0: add(0,T+rng.uniform(0,.008),TI[ix(r,14,2)],.36*g,pan(x))
            elif ty==1: add(0,T,elastico(float(np.interp(np.log(r),[np.log(16),np.log(78)],[300,112]))*rng.uniform(.97,1.04)),.46*g,pan(x))
            else: add(0,T,modes(1850,[(1,.5,.05),(1.6,.35,.035),(2.9,.2,.02)],.25),.20*g,pan(x))
# piena: l'elastico geme, le lame tremano
d=TS-TR;t=t_(d);u=t/d;f=70+70*u**1.6;ge=np.sin(2*np.pi*np.cumsum(f*(1+.05*np.sin(2*np.pi*9*t)))/SR);ge=ge+.5*np.sin(4*np.pi*np.cumsum(f)/SR+np.sin(2*np.pi*23*t));add(2,TR,fade(ge*(.15+.85*u**1.5)*(1+.5*np.sin(2*np.pi*(8+10*u)*t)),1500,400),.16)
k=0;T=TR+.1
while T<TS-.05:
    add(1,T,modes(rng.uniform(1500,2400),[(1,.5,.02),(1.7,.3,.012),(2.8,.2,.006)],.12),.05+.07*(T-TR)/d,rng.uniform(-.5,.5));add(0,T+.02,TI[int(rng.integers(8,16))],.05+.07*(T-TR)/d,rng.uniform(-.5,.5));T+=rng.uniform(.03,.09)
# schiocco: frusta, colpo basso, e cinquecento caramelle sul marmo
t=t_(1.2);fr=noise(1.2,1500,11000)*np.exp(-t/.007)*.9+noise(1.2,300,2000)*np.exp(-t/.035)*.5;ba=np.sin(2*np.pi*np.cumsum(44+95*np.exp(-t/.05))/SR)*np.exp(-t/.20)*1.3;add(2,TS-.002,fade(fr+ba,10,3000),.72);add(2,TS+.03,elastico(210,2.2),.35,-.3);add(2,TS+.11,elastico(150,2.5),.25,.3)
for q in range(210):
    u=rng.gamma(1.7,.19)+.02;kk=int(rng.integers(5,18));add(0,TS+u,TI[kk],.15*np.exp(-u/.6)*rng.uniform(.35,1),rng.uniform(-.95,.95))
t=t_(.8);add(2,TS+.02,fade(noise(.8,500,4500)*np.exp(-t/.22)*np.minimum(1,t/.02)),.07)
# la nuova scivola sul marmo, l'elastico cade sulle viti
d=D-TE;t=t_(d);add(2,TE,fade(noise(d,350,1700)*np.sin(np.pi*np.clip(t/d,0,1))**1.3,2000,2500),.040)
t=t_(.5);add(2,TN-.30,fade(noise(.30,500,2400)*(t_(.30)/.30)**2),.05);add(2,TN,fade(np.sin(2*np.pi*(95*t+1.2*(1-np.exp(-t/.02))))*np.exp(-t/.06)+noise(.5,300,1800)*np.exp(-t/.010)*.4),.50);add(2,TN+.01,elastico(128,1.3),.42)
master(True)

import sys;sys.path.insert(0,'../cerchio_base');from suoni import *
E=np.fromfile('ev.bin','f4').reshape(-1,5);M=np.fromfile('meta.bin','f4').reshape(-1,16);D=len(M)/60;setup(D);nn=lambda T:M[min(int(T*60),len(M)-1),1]
def scoppio(f,w=1.):      # pellicola che cede: schiocco secchissimo, poi l'aria dentro (nota che sale)
    t=t_(.24);c=noise(.24,1800,9000)*np.exp(-t/.0032)*.55+noise(.24,500,2400)*np.exp(-t/.010)*.30;p=2*np.pi*np.cumsum(f*(1+.9*(1-np.exp(-t/.020))))/SR
    return fade(c*w+np.sin(p)*np.exp(-t/.034)*np.minimum(1,t/.0012)*.9,20,900)
def carillon(f): return modes(f,[(1,.9,.16),(2.0,.35,.09),(3.01,.20,.05),(5.4,.10,.02)],.55)
def bolla(f):             # due bolle che si sfiorano: gomma d'aria, morbidissima
    t=t_(.20);return fade(np.sin(2*np.pi*f*(t+.004*np.sin(2*np.pi*17*t)))*np.exp(-t/.042)*np.minimum(1,t/.006)+noise(.20,300,1200)*np.exp(-t/.018)*np.minimum(1,t/.004)*.10)
def tira(d=.30): t=t_(d);u=t/d;return fade(noise(d,2500,6500)*np.sin(np.pi*u)**2*.5+np.sin(2*np.pi*(300+160*u)*t)*np.sin(np.pi*u)**2*.12)
def lancio(d=.17): t=t_(d);u=t/d;return fade(noise(d,1400,7500)*u**1.8*np.clip((1-u)/.05,0,1),200,150)
def ago(v=1.):            # si pianta nel telaio: tac di legno e acciaio sottile che canta
    t=t_(1.0);f=rng.uniform(.98,1.03);x=np.sin(2*np.pi*(185*t+.5*(1-np.exp(-t/.006))))*np.exp(-t/.030)*.9+noise(1.,900,4200)*np.exp(-t/.004)*.25
    for r,a,q in((1,.20,.24),(2.76,.16,.17),(5.40,.10,.10),(8.93,.05,.05)): x+=a*np.sin(2*np.pi*f*690*r*t*(1+.0006*np.sin(2*np.pi*26*t))+r)*np.exp(-t/q)
    return fade(x*v,20,4000)
def sfila(d=.55): t=t_(d);u=t/d;return fade(noise(d,3000,8000)*np.sin(np.pi*u)**1.5*.35+noise(d,500,1500)*np.sin(np.pi*u)**2*.25)
CA=[carillon(nt(k,311)) for k in range(18)];BO=[bolla(nt(k,175)) for k in range(18)]
ix=lambda r,a,b:int(np.clip(np.interp(np.log(r),[np.log(15),np.log(116)],[a,b])+rng.integers(-1,2),0,17))
last5=-1
for T,ty,x,r,v in E:
    ty=int(ty);p=float(np.clip((x-540)/500,-1,1))*.6
    if ty==3: add(1,T,tira(),.055,p)
    if ty==4: add(1,T-.02,lancio(),.16,p)
    if ty==5: add(1,T-.002,ago(1. if T-last5>.03 else .6),.40 if v==0 else .30,p);last5=T
    if ty==6: add(1,T,sfila(),.05,p)
    if ty==7: add(2,T,lancio(.12),.05,pan(x))
last=-1
for T,_,x,r,n in E[E[:,1]==2]:
    if T-last<.012: continue
    last=T;den=1/(1+n/55)**.38;f=float(np.interp(np.log(r),[np.log(15),np.log(116)],[900,250]))*rng.uniform(.94,1.07)
    add(0,T,scoppio(f),.66*den,pan(x));add(0,T+.03,CA[ix(r,13,4)],.17*den,pan(x)-.2);add(0,T+.085,CA[ix(r,15,6)],.13*den,pan(x)+.2)
for ty in(0,1,11):
    e=E[E[:,1]==ty];s=(e[:,0]/.03).astype(int)
    for u in np.unique(s):
        q=e[s==u];q=q[np.argsort(-q[:,4]*q[:,3])][:2]
        for T,_,x,r,v in q: add(0,T,BO[ix(r,14,1)],(.34 if ty==1 else .28)*min(v/380,1)**.8/(1+nn(T)/40)**.5,pan(x))
# onda finale: ogni bolla ha il suo schiocco, le note scendono man mano che restano in poche
ev=E[E[:,1]==9];last=-1;N0=len(ev);d=ev[-1,0]-ev[0,0]+.3;t=t_(d);add(2,ev[0,0]-.05,fade(noise(d,2500,9000)*np.clip(t/.15,0,1)*np.exp(-t/.7)),.045)
for j,(T,_,x,r,n) in enumerate(ev):
    g=.34 if T-last>.008 else .17;last=T;f=float(np.interp(np.log(r),[np.log(15),np.log(80)],[1050,330]))*rng.uniform(.9,1.1)
    add(0,T,scoppio(f,.8),g,pan(x))
    if j%3==0: add(0,T+.01,CA[int(np.clip(16-12*(T-ev[0,0])/(ev[-1,0]-ev[0,0]+.01)+rng.integers(-1,2),0,17))],.10,pan(x))
T0=float(E[E[:,1]==10][0,0])+.25;d=D-T0;t=t_(d);u=t/d      # l'ultima si rigonfia: soffio dolce che sale
add(2,T0,fade(noise(d,300,1100)*np.sin(np.pi*np.clip(u*1.1,0,1))**1.5*.5+np.sin(2*np.pi*np.cumsum(150+150*u**1.5)/SR)*np.sin(np.pi*np.clip(u*1.05,0,1))**2*.8,2000,3000),.12)
for j,k in enumerate((4,6,8,11)): add(2,T0+.35+.22*j,CA[k],.13,(-.4,.4,-.2,.2)[j])
master(True)

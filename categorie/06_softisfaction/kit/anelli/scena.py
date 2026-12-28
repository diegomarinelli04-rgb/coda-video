from race import *
NR=12;R0=.57;DR=.146;RB=.060;Rb=.168;CY=5.78;X1=2.46;Y0=1.52;ZF=.42;ZR=.175;G=11.;GAP=.49
CFG_=dict(CFG);CFG_.update(eye=(0,10.2,15.0),tgt=(0,4.92,.2),wid=5.42,wall=(0xCBD9E0,0xB2C5D0),wood=1,sun=(-.62,1.0,1.0))
def course_():
    t=Track();t.box(0,Y0-.07,0,X1+.14,.07,0,ZF+.02,0,.03);
    for s in(-1,1): t.box(s*(X1+.07),Y0+.36,np.pi/2,.50,.07,0,ZF+.02,0,.03)
    return t
def geo(): np.array([NR,R0,DR,RB,Rb,CY,X1,Y0,ZF,ZR,G,GAP,0,0,0,0],'f4').tofile('geo.bin')
def sim(*a): return [float(v) for v in subprocess.run(['./sim',*map(str,a)],capture_output=True,text=True).stdout.split()]
def scegli(n=120000):
    import multiprocessing as mp
    geo()
    with mp.Pool(2) as p: L=p.map(sim,range(1,n),chunksize=200)
    best=[]
    for s,l in enumerate(L,1):
        t=np.array(l[2:2+NR]);p=l[2+NR:]
        if l[0]<NR: continue
        d=np.diff(np.r_[0,t]);sc=0
        if not(21<t[-1]<27.5) or t[0]>1.3 or np.diff(t).min()<.22 or p[1]<.3 or p[2]<.3 or abs(p[0])>1.9: continue
        want=np.linspace(1.3,2.6,NR);sc=np.abs(np.log(d/want)).mean()+2*max(0,.5-d.min())+.5*max(0,d.max()-4.2)+.4*max(0,2.2-d[-1]);best.append((round(sc,2),s,t.round(1).tolist(),p))
    best.sort();return best
if __name__=='__main__':
    if len(sys.argv)>1: geo();print(sim(int(sys.argv[1]),'out.bin','ev.bin'))
    else:
        b=scegli();print(len(b));[print(q) for q in b[:6]];print(sim(b[0][1],'out.bin','ev.bin'))

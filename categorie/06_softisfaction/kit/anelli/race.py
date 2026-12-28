import numpy as np,ctypes as ct,cv2,os,sys,subprocess,json
from track import *
W,H=1080,1920;fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));ip=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_int))
R_=.135
def course():
    t=Track()
    t.ramp(-2.2,8.02,1.45,7.50);t.stop(-2.22,7.9,8.45);t.gate(-.62,7.98)
    t.stop(2.24,6.85,7.75);t.ramp(2.24,6.90,-1.45,6.34);t.tunnel(2.24,6.90,-1.45,6.34,.47,.88)
    t.stop(-2.24,5.72,6.62);t.ramp(-2.24,5.78,-.35,5.47)
    t.stop(-1.62,3.95,4.95);t.stop(1.62,3.95,5.30);t.pegs(-1.12,1.12,3.98,4.98,.56,.33)
    t.ramp(-1.75,3.86,-.26,3.40,lip=True);t.ramp(1.75,3.86,.26,3.40)
    t.stop(-1.0,2.62,3.20);t.ramp(-1.0,2.72,1.5,2.36);t.tunnel(-1.0,2.72,1.5,2.36,.42,.86)
    t.stop(2.24,1.70,2.62);t.ramp(2.24,1.76,-1.45,1.20);t.tunnel(2.24,1.76,-1.45,1.20,.22,.52)
    t.stop(-2.24,.52,1.45);t.ramp(-2.24,.58,1.30,.10);t.stop(1.32,.0,.62)
    t.fin=(1.30-.045-R_,.12+R_);t.start=(-.62-.045-R_,7.80);return t
def gen(seed):
    '''pista casuale: pezzi scelti dall'alto in basso, direzione che si alterna'''
    r=np.random.default_rng(seed);t=Track();y=7.95;d=1
    a,b=-2.2,r.uniform(1.25,1.5);s=r.uniform(.13,.16);t.ramp(a,y,b,y-s*(b-a));t.stop(-2.22,y-.1,y+.45);gx=r.uniform(-.75,-.45);t.gate(gx,y-s*(gx-a)+.17);t.start=(gx-.045-R_,y-s*(gx-a)-.05);y-=s*(b-a);d=-1;last=''
    mods=[]
    while y>2.35:
        o=[m for m in ('tunnel','ramp','pegs','steps','split') if m!=last and not(m in('pegs','split') and (y<3.9 or m in mods))];m=str(r.choice(o,p=(lambda w:w/w.sum())(np.array([{'tunnel':3,'ramp':1,'pegs':3,'steps':2,'split':2}[k] for k in o],float))));mods.append(m);last=m
        if m in('tunnel','ramp','steps'):
            y0=y-.62;x0,x1=-d*2.24,d*r.uniform(1.25,1.5);sl=r.uniform(.12,.16);L=abs(x1-x0)
            t.stop(x0,y0-.05,y0+.85)
            if m=='steps':
                k=3;xs=np.linspace(x0,x1,k+1);yy=y0
                for q in range(k): t.ramp(xs[q],yy,xs[q+1]-d*(.0),yy-.10*abs(xs[q+1]-xs[q]));yy-=.10*abs(xs[q+1]-xs[q])+.13
                y=yy+.13
            else:
                t.ramp(x0,y0,x1,y0-sl*L)
                if m=='tunnel':
                    a_=r.uniform(.46,.52);t.tunnel(x0,y0,x1,y0-sl*L,a_,min(.93,a_+r.uniform(.25,.42)))
                y=y0-sl*L
            d=-d
        else:
            # prima una rampa corta che porta verso il centro, poi chiodi o cuneo e imbuto
            x0=-d*2.24;y0=y-.62;t.stop(x0,y0-.05,y0+.85);t.ramp(x0,y0,-d*.35,y0-.30);y=y0-.30
            t.stop(-1.62,y-1.62,y-(.05 if d<0 else .52));t.stop(1.62,y-1.62,y-(.52 if d<0 else .05))
            if m=='pegs': t.pegs(-1.12,1.12,y-1.50,y-.50,r.choice([.54,.56,.58]),.33)
            else:
                t.box(-.36,y-.80,.62,.46,.05,0,.66,0);t.box(.36,y-.80,-.62,.46,.05,0,.66,0);t.peg(0,y-.47,.06)
                for x in(-1.22,1.22): t.peg(x,y-1.22)
            y-=1.62;t.ramp(-1.75,y,-.26,y-.44);t.ramp(1.75,y,.26,y-.44);y-=.44;d=1 if r.random()<.5 else -1
            y0=y-.62;t.stop(-d*1.0,y0-.08,y0+.50);x1=d*r.uniform(1.35,1.5);t.ramp(-d*1.0,y0,x1,y0-.36);t.tunnel(-d*1.0,y0,x1,y0-.36,.44,.84);y=y0-.36;d=-d
    y0=y-.62;x0=-d*2.24;x1=d*1.30;t.stop(x0,y0-.05,y0+.85);t.ramp(x0,y0,x1,y0-.46);t.stop(x1+d*.02,y0-.56,y0+.06);t.fin=(x1-d*(.045+R_),y0-.44+R_);t.mods=mods;t.ybot=y0-.6;return t
CFG=dict(eye=(0,13.7,13.6),tgt=(0,5.42,.25),wid=5.1,sun=(-.55,1.15,.80),wall=(0xE9DFCD,0xD8CAB2),wood=0,g=11.)
def build(t,C):
    D,M,lo,h=sdf(t,pin=False)
    with open('grid.bin','wb') as f: f.write(np.array(D.shape,'i4').tobytes()+np.array([*lo,h,R_,*t.start,C['g']],'f4').tobytes()+D.tobytes()+np.array([*t.pin,*t.fin],'f4').tobytes()+np.array([3],'i4').tobytes())
def par(fn,shape,n):
    import multiprocessing as mp
    bs=[mp.RawArray('f',int(np.prod(s))) for s in shape];arr=[np.frombuffer(b,'f4').reshape(s) for b,s in zip(bs,shape)];ctx=mp.get_context('fork');q=ctx.Value('i',0);st=16
    def w():
        while 1:
            with q.get_lock(): a=q.value;q.value+=st
            if a>=n: return
            fn(a,min(n,a+st),arr)
    ps=[ctx.Process(target=w) for _ in range(2)];[p.start() for p in ps];[p.join() for p in ps];return [np.array(a) for a in arr]
def compile_(C):
    v=lambda a:"{%s}"%",".join(f"{float(x):.4f}f" for x in a);lin=lambda h:v([(((h>>k&255)/255+.055)/1.055)**2.4 for k in(16,8,0)])
    open('cfg.h','w').write(f"#define W {W}\n#define H {H}\n#define EYE {v(C['eye'])}\n#define TGT {v(C['tgt'])}\n#define WID {C['wid']}f\n#define SUND ((V){v(C['sun'])})\n#define WALLA ((V){lin(C['wall'][0])})\n#define WALLB ((V){lin(C['wall'][1])})\n#define WOOD {C['wood']}\n#define LEAVES {{{{-99,-99,0,1,0}}}}\n")
    subprocess.run("gcc -O3 -march=native -ffast-math -shared -fPIC r.c -o r.so -lm 2>/dev/null",shell=True,check=True)
KEEP=[]
def load(t,C,pin):
    L=ct.CDLL('./r.so');m=mesh(t,pin);KEEP.append(m);V,N,F,M=m;L.setscene(fp(V),fp(N),ip(M),len(V),ip(F),len(F));return L
def bake(t,C,ns=49):
    """due piatti: con il perno di partenza e senza"""
    L=load(t,C,True);ind,=par(lambda a,b,o:L.indirect(a,b,ns,fp(o[0])),[(H//2,W//2,8)],H//2);d=ind[...,:3].copy()
    for _ in range(3): d=cv2.bilateralFilter(d,9,.10,3)
    ind[...,:3]=d;ind=np.ascontiguousarray(ind);sh=[(H,W,3),(H,W,3),(H,W,6),(H,W)];A=par(lambda a,b,o:L.plate(a,b,fp(ind),*[fp(x) for x in o]),sh,H)
    L=load(t,C,False);px=t.pin;i2,=par(lambda a,b,o:L.indirect(a,b,ns,fp(o[0])),[(H//2,W//2,8)],H//4)
    k=(ind[...,7]!=i2[...,7])&(i2[...,7]>0);k=cv2.dilate(k.astype('u1'),np.ones((25,25)))>0;k[H//4:]=False;i2[...,:3]=cv2.bilateralFilter(i2[...,:3].copy(),9,.2,3);ind[k]=i2[k];ind=np.ascontiguousarray(ind);B=par(lambda a,b,o:L.plate(a,b,fp(ind),*[fp(x) for x in o]),sh,H);np.savez('plate.npz',*A,*B)

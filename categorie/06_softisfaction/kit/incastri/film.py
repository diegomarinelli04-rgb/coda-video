import numpy as np,ctypes as ct,cv2,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt
W,H=1080,1920;NC=15;PX,PY,TK,PH=2.16,2.14,1.15,1.115;BY=5.72;sm=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1));pi=np.pi
def compile_(): subprocess.run("gcc -O3 -march=native -ffast-math -shared -fPIC r.c -o r.so -lm",shell=True,check=True)
# ---- sagome
def shape(name):
    N=2048;im=np.zeros((N,N),'u1');th=np.linspace(0,2*pi,1440,endpoint=False);P=None;S=lambda p:((np.asarray(p)*[1,-1]/1.2*.5+.5)*N*16).astype(np.int32);po=lambda r,t:np.stack([r*np.cos(t),r*np.sin(t)],1);fill=lambda p,c=1:cv2.fillPoly(im,[S(p)],c,shift=4);ci=lambda x,y,r,c=1:fill(po(r*np.ones(720),np.linspace(0,2*pi,720,endpoint=False))+[x,y],c);rot=lambda p,a:np.asarray(p)@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);bl=26
    if name=='ring': ci(0,0,.86);ci(0,0,.47,0)
    if name=='star': fill([((.94 if k%2==0 else .44)*np.cos(pi/2+k*pi/5),(.94 if k%2==0 else .44)*np.sin(pi/2+k*pi/5)-.04) for k in range(10)]);bl=34
    if name=='heart': x=16*np.sin(th)**3;y=13*np.cos(th)-5*np.cos(2*th)-2*np.cos(3*th)-np.cos(4*th);fill(np.stack([x/18.2,(y+2.4)/17.2],1))
    if name=='gear':
        ci(0,0,.68)
        for k in range(9): fill(rot([(.5,-.16),(.90,-.105),(.90,.105),(.5,.16)],k*2*pi/9))
        ci(0,0,.27,0);bl=16
    if name=='plus': a=.30;b=.84;fill([(-b,-a),(b,-a),(b,a),(-b,a)]);fill([(-a,-b),(a,-b),(a,b),(-a,b)]);bl=44
    if name=='moon': ci(-.02,0,.88);ci(.40,.14,.68,0);bl=30
    if name=='flower':
        for k in range(6): ci(.50*np.cos(k*pi/3+.3),.50*np.sin(k*pi/3+.3),.36)
        ci(0,0,.5);bl=22
    if name=='tri': fill(po(np.ones(3)*1.02,np.array([pi/2,pi*7/6,pi*11/6]))-[0,.14]);bl=60
    if name=='drop': t=th;x=.72*np.sin(t)*np.sin(t/2)**1.6;fill(np.stack([x*1.18,.86*np.cos(t)],1));bl=20
    if name=='puzzle': a=.56;fill([(-a,-a),(a,-a),(a,a),(-a,a)]);ci(.72,0,.21);ci(0,.72,.21);ci(-.42,0,.21,0);ci(0,-.42,.21,0);bl=24
    if name=='hex': fill(po(np.ones(6)*.92,np.arange(6)*pi/3+.2));bl=30
    if name=='bolt': fill([(.22,.95),(-.60,-.10),(-.08,-.10),(-.24,-.95),(.60,.18),(.08,.18)]);bl=22
    if name=='clover':
        for x,y in((.36,.36),(-.36,.36),(.36,-.36),(-.36,-.36)): ci(x,y,.42);ci(0,0,.2)
        bl=22
    if name=='wave':
        x=np.linspace(-.80,.80,400);y=.34*np.sin(x*pi/.80);fill(np.r_[np.stack([x,y+.30],1),np.stack([x,y-.30],1)[::-1]])
        ci(-.80,0,.30);ci(.80,0,.30);bl=16
    if name=='arrow': fill([(0,.92),(.80,.10),(.34,.10),(.34,-.84),(-.34,-.84),(-.34,.10),(-.80,.10)]);bl=30
    g=cv2.GaussianBlur(im.astype('f4'),(0,0),bl)>.5;d=(edt(~g)-edt(g)).astype('f4');d+=.5*np.where(g,1,-1);d*=2.4/N;return cv2.resize(d,(512,512),interpolation=cv2.INTER_AREA)
# celle da in basso a sinistra (0) a in alto a destra (14)
NAME=['moon','gear','drop', 'plus','flower','bolt', 'ring','star','puzzle', 'tri','clover','heart', 'wave','hex','arrow']
c_=lambda h:(np.array([int(h[i:i+2],16) for i in(0,2,4)])/255.)**2.2
COL=np.array([c_(h) for h in['E3A93C','AEB8C6','2F7BEA', 'E8483F','C25BE0','F2C230', 'F0764A','F6BE45','20B08A', '3FA9F5','2EBD6B','F0436E', '6C5CE7','D88C5A','18B7C4']],'f4')
ANG=np.array([.25,.1,-.35, .3,0,.12, 0,.12,-.2, .15,.35,-.12, .25,.0,-.5]) # orientamento dei fori
# ---- copione: cella, istante d'arrivo all'imbocco, modo
KV=.70   # ritmo lento (Diego 29/12): avvicinamento e ingresso a 0,7x, almeno 1,1 s a pezzo
G_=55.;SQ=[(7,.32,'drop',0),(3,1.50,'spin',-1),(14,2.72,'slide',1),(1,3.86,'spin',1),(11,5.04,'flip',-1),(6,6.26,'slide',-1),(9,7.38,'flip',1),(5,8.54,'drop',0),(13,9.66,'spin',1),(0,10.86,'slide',-1),(8,11.98,'flip',1),(12,13.12,'drop',0),(2,14.24,'spin',-1),(10,15.40,'flip',-1),(4,17.05,'sink',0)]
T_IN={'drop':.20/KV,'spin':.24/KV,'slide':.24/KV,'flip':.20/KV,'sink':1.55}
TP=19.20;TPD=1.20;TB=20.68;TBD=.62;END=21.65;NF=int(round(END*60));END=NF/60   # piatto che si sfila, torna, fine
CC=lambda k:np.array([(k%3-1)*PX,(k//3-2)*PY])
def Rz(a): c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def Rax(ax,a): ax=np.asarray(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def plate(t):   # quanto e' sfilato
    t=t%END;a=sm((t-TP)/TPD)**1.15;b=sm((t-TB)/TBD);return -11.6*a*(1-b)
def tfall(k):   # il pezzo cade quando il bordo del piatto lo libera
    y=CC(k)[1]+.55;lo,hi=TP,TP+TPD
    for _ in range(40):
        m=(lo+hi)/2
        if BY-.05+plate(m)>y-1.25: lo=m
        else: hi=m
    return hi+.012*((k*7)%5)
TF={k:tfall(k) for k in range(NC)}
def state(k,t0,mode,sd,t):   # ('no'|'mov'|'set', R, centro, z base)
    x,y=CC(k);d=T_IN[mode];rg=np.random.default_rng(k+50);u=t-t0
    if t>=TF[k]:
        z=-TK-.5*70*(t-TF[k])**2;return ('set',None,None,z) if z>-4.6 else ('no',None,None,0)
    if u>=d: return 'set',None,None,-TK
    I=np.eye(3)
    if u>=0:
        s=u/d
        if mode=='sink': z=-TK*(.10*(1-np.exp(-u/.05))+.90*np.where(s<1,(1-(1-s)**1.55)*.35+.65*s**1.25,1))
        else: z=-TK*(1-(1-s)**1.9)
        return 'mov',I,np.array([x,y,z+PH/2]),z
    v=-u*KV;z0=PH/2+.004
    if mode in('drop','spin','sink'):
        v0={'drop':9.,'spin':7.,'sink':3.}[mode];z=v0*v+.5*G_*v*v
        if z>26: return 'no',None,None,0
        sw=1.4*sd*v*v if mode=='spin' else .5*(rg.random()-.5)*v*v;a=(sd*(5.2*v+2.0*v*v) if mode=='spin' else .5*(rg.random()-.5)*v*v*2);tl=.55*(rg.random()-.5)*np.clip((v-.06)*3,0,2)**2
        return 'mov',Rax([np.cos(k),np.sin(k),0],tl)@Rz(a),np.array([x+sw,y,z+z0]),z
    if mode=='slide':   # scivola sulla pietra e rallenta fino al foro
        mu=9.;v0=1.6;s=v0*v+.5*mu*v*v
        if s>9: return 'no',None,None,0
        q=.10*(1 if k%2 else -1);return 'mov',Rz(sd*(.38*s)*.5),np.array([x+sd*s,y+q*s,z0+.004]),0.
    if mode=='flip':   # lanciato di lato, fa una capriola e arriva piatto
        vz=8.;z=vz*v-.0+.5*0*v;g=30.;T=.95;z=11.5*v-.5*g*v*v+ .5*g*v*v*0;z=np.where(True,14.*v-13.5*v*v,0);s=sd*(3.6*v+4.6*v*v)
        if abs(s)>8.5 or v>1.0: return 'no',None,None,0
        w=float(np.clip((v-.05)/.75,0,1.6));a=2*pi*(w*w*(3-2*w) if w<1 else 1+(w-1)*1.2);return 'mov',Rax([.15,1,.1*sd],-sd*a)@Rz(sd*.9*w),np.array([x+s,y+.5*s*.2,float(z)+z0+1.05*np.sin(min(a,2*pi)/2)**2*.9]),float(z)
def states(t):   # con riaggancio: cio che sta per arrivare all'inizio si vede gia alla fine
    out={}
    for k,t0,mode,sd in SQ:
        s=state(k,t0,mode,sd,t)
        if t>TF[k]+.3 or (t>END-1.9 and s[0]=='no'): s=state(k,t0,mode,sd,t-END)
        out[k]=s
    return out
fp=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));c4=lambda a:np.ascontiguousarray(np.asarray(a,'f4'));f_=ct.c_float
LD=np.array([-.50,.42,.88]);LD/=np.linalg.norm(LD)
EL=np.radians(63);TG=np.array([0,-.24,-.3]);D=46.;FW=-np.array([0,-np.cos(EL),np.sin(EL)]);RT=np.array([1.,0,0]);UP=np.cross(RT,FW);EYE=TG-FW*D;CAM=c4(np.r_[EYE,FW,RT,UP,7.62/W/D])
JIT=[(.375,.125,-.375),(.875,.375,-.125),(.125,.625,.125),(.625,.875,.375)]
Lib=None;K=[]
def setup():
    global Lib,CACHE,KEY
    Lib=ct.CDLL('./r.so')
    if not os.path.exists('st.npy'):
        o=[]
        for n,a in zip(NAME,ANG):
            d=shape(n);M=cv2.getRotationMatrix2D((255.5,255.5),np.degrees(a),1);o.append(cv2.warpAffine(d,M,(512,512),borderMode=cv2.BORDER_REPLICATE)[::-1])
        np.save('st.npy',np.array(o,'f4'))
    st=c4(np.load('st.npy'));g=np.random.default_rng(3);nz=cv2.GaussianBlur(np.tile(g.normal(size=(1024,1024)),(1,1)).astype('f4'),(0,0),.8,borderType=cv2.BORDER_WRAP if 0 else cv2.BORDER_REFLECT);nz=c4(nz/nz.std());co=c4(COL*.92+.03);l=c4(LD);K.extend([st,nz,co,l]);Lib.init(fp(st),fp(co),fp(l),fp(nz))
    CACHE=[dict(col=np.zeros((H,W,3),'f4'),pos=np.zeros((H,W,3),'f4'),mat=np.zeros((H,W),'u1'),key=None) for _ in JIT]
def raw(t):
    acc=np.zeros((H,W,3),'f4')
    for (jx,jy,jt),C in zip(JIT,CACHE):
        tt=t+jt*.42/60;S=states(tt);cz=np.zeros(NC,'f4');on=np.zeros(NC,'i4');mv=[];mi=[];sp=[];fall=False
        for k,(m,R,c,z) in S.items():
            if m=='set': on[k]=1;cz[k]=z;fall|=z<-TK-1e-4
            if m=='mov': mv.append(np.r_[R.ravel(),c]);mi.append(k);sp.append([*c,1.25])
        py=float(plate(tt));hol=fall or py<-1e-4
        def go(o_,store,mv_,mi_,sp_,h,on_,cz_,py_):
            M_=c4(mv_ if len(mv_) else np.zeros((1,12)));I_=np.ascontiguousarray(np.array(mi_ if len(mi_) else [0],'i4'));Sp=c4(sp_ if len(sp_) else np.zeros((1,4)));ip=ct.POINTER(ct.c_int)
            Lib.render(W,H,0,H,fp(CAM),f_(jx),f_(jy),fp(o_),fp(C['col']),fp(C['pos']),C['mat'].ctypes.data_as(ct.c_char_p),fp(cz_),on_.ctypes.data_as(ip),f_(py_),len(mv_),fp(M_),I_.ctypes.data_as(ip),fp(Sp),len(sp_),store,int(h))
        o=np.empty((H,W,3),'f4');s_on=on.copy();s_cz=np.full(NC,-TK,'f4')
        if hol: s_on=C['key'].copy() if C['key'] is not None else s_on
        if C['key'] is None: go(o,2,[],[],[],False,s_on,s_cz,0.)
        elif (C['key']!=s_on).any(): go(o,1,[],[],[[*CC(k),-TK+PH/2,1.6] for k in np.where(C['key']!=s_on)[0]],False,s_on,s_cz,0.)
        C['key']=s_on;go(o,0,mv,mi,sp,hol,on,cz,py);acc+=o
    return acc/len(JIT)
FN='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def layer(rows):
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m)
    for y,s,t in rows: d.text((W/2,y),t,font=ImageFont.truetype(FN,s),fill=255,anchor='mm')
    return np.array(m).astype('f4')[...,None]/255
TXT=layer([(168,66,'Everything fits. First try.')])
yy,xx=np.mgrid[0:H,0:W].astype('f4');VIG=(1-.24*sm((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.40)/.40))[...,None].astype('f4')
HIT=[(t0+T_IN[m]*(.55 if m!='sink' else .98),1. if m!='sink' else 1.8) for _,t0,m,_ in SQ]+[(TB+TBD*.8,1.5)]
def shot(img,t):   # la camera respira; ogni incastro la fa vibrare appena
    a=2*pi*t/END;z=1.018+.012*np.sin(a-1.2);dx=3.5*np.sin(a);dy=4*np.cos(2*a)*.6
    for h,g in HIT:
        u=(t-h)%END
        if u<.4: dy+=g*2.4*np.exp(-u/.06)*np.cos(u*95);dx+=g*.8*np.exp(-u/.05)*np.sin(u*120)
    A=np.array([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]],'f4');return cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def grade(x,t):
    x=np.maximum(x,0)*VIG*1.02;lo=cv2.resize(np.minimum(np.maximum(x-1.0,0),4),(W//4,H//4),interpolation=cv2.INTER_AREA);x=x+cv2.resize(.10*cv2.GaussianBlur(lo,(0,0),2.5)+.06*cv2.GaussianBlur(lo,(0,0),10),(W,H));x=np.clip(x*(2.51*x*.62+.03)/(x*(2.43*x*.62+.59)+.14)*1.0,0,1)
    x=x**(1/2.2);g=np.random.default_rng(int(t*60)).normal(size=(H//2,W//2,1)).astype('f4');x=x*255+cv2.resize(g,(W,H))[...,None]*1.3;return x
def draw(i):
    t=i/60;x=grade(shot(raw(t),t),t);k=max(1-sm((t-3.2)/.5),sm((t-END+.45)/.4))
    if k>0: q=TXT*k*.94;x=x*(1-q)+np.array([38,44,46],'f4')*q
    return x.clip(0,255).astype('u1')
if __name__=='__main__':
    L=[];compile_();setup();import time
    for a in sys.argv[2:]: z=time.time();f=draw(int(float(a)*60));print(a,round(time.time()-z,1),flush=True);L.append(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA))
    [cv2.imwrite(f"f{j}.png",0) for j in []];cv2.imwrite(sys.argv[1],np.hstack(L)[...,::-1],[1,93])

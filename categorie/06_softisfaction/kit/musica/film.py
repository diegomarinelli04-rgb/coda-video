from race import *
from song import *
from PIL import Image,ImageDraw,ImageFont
CFG_=dict(CFG);CFG_.update(eye=(0,12.6,14.2),tgt=(0,4.80,.25),wid=5.45,wall=(0x64786F,0x4F625B),wood=0,sun=(-.5,1.05,.95))
TW=TE+.95;END=TE+3.4;NF=int(END*60);Lib=None
def setup():
    global Lib,PLT,BIDM
    Lib=load(course_(),CFG_,False);z=np.load('plate.npz');PLT=[np.ascontiguousarray(z[k]) for k in z.files];g1,g2=[np.ascontiguousarray(a) for a in np.load('g.npz').values()];Lib.setplate(*[fp(a) for a in PLT],fp(g1),fp(g2));KEEP.extend([g1,g2])
    G_=PLT[2];BIDM=np.zeros((H_,W),'u1');x,y,zz=G_[...,0],G_[...,1],G_[...,2]
    for i,(cx,cy,a,hl) in enumerate(BAR):
        u=(x-cx)*np.cos(a)+(y-cy)*np.sin(a);v=-(x-cx)*np.sin(a)+(y-cy)*np.cos(a);BIDM[(np.abs(u)<hl+.03)&(np.abs(v)<HT+.03)&(zz>.03)]=i+1
    for _ in range(2): d=cv2.dilate(BIDM,np.ones((3,3),'u1'));BIDM=np.where((BIDM==0)&(zz>.05)&(y>.75),d,BIDM)
    BIDM=np.ascontiguousarray(BIDM);Lib.setbars(BIDM.ctypes.data_as(ct.POINTER(ct.c_uint8)))
import race;H_=race.H
rng=np.random.default_rng(7);BE_=[]
HITS=[h for h in H if h['bar']>=0]
PAL=np.array([[.98,.72,.22],[.96,.16,.12],[.98,.50,.08],[.95,.85,.12],[.12,.78,.30],[.12,.45,.95],[.62,.22,.92]])
for h in HITS:
    c=COL[h['bar']];k=1+int(np.argmin(((PAL[1:]-c)**2).sum(1)))
    for _ in range(9 if h['main'] else 3): BE_.append((h['t'],h['x']+rng.uniform(-.16,.16),h['y']-R0+.05,rng.uniform(.68,.84),rng.normal(0,1.05),rng.uniform(1.4,3.9),rng.uniform(.028,.055),k,rng.integers(1e6)))
def state(t):
    B=np.zeros((N,8),'f4')
    for i in range(N):
        cx,cy,a,hl=BAR[i];hs=[h for h in HITS if h['bar']==i and h['t']<=t];k=e=0.
        if hs: k=min(1,(t-hs[0]['t'])/.05);e=sum(np.exp(-(t-h['t'])/.17)*(1. if h['main'] else .35) for h in hs)*min(1,(t-hs[0]['t'])/.015+.4)
        w=t-(TW+(7.9-cy)*.075)
        if w>0: e+=1.15*np.exp(-w/.32)*min(1,w/.04)
        w=t-(TW+1.05)
        if w>0: e+=.75*np.exp(-w/.6)*min(1,w/.05)
        B[i]=[*COL[i],k,e,cx,cy,0]
    M=np.zeros((250,10),'f4');p=pos(t);x0=p[0];v=(pos(t+.004)-pos(t-.004))/.008;roll=ROLL[min(int(max(t,0)*240),len(ROLL)-1)];M[0]=[p[0],p[1],.33,np.cos(roll/2),.25*np.sin(roll/2),.1*np.sin(roll/2),.96*np.sin(roll/2),R0,0,0];n=1
    for (t0,x,y,z,vx,vy,r,k,sd) in BE_:
        u=t-t0
        if u<0 or u>2.2 or n>=250: continue
        Y=y+vy*u-4.6*u*u;X=x+vx*u*(1-.12*u);
        if Y<-1.2: continue
        q=(sd%628)/100+u*9;M[n]=[X,Y,z,np.cos(q),np.sin(q),0,0,r*min(1,u/.05+.3),k,1];n+=1
    return np.ascontiguousarray(B),np.ascontiguousarray(M)
_t=np.arange(0,END+1,1/240);_x=np.array([pos(a)[0] for a in _t]);ROLL=-np.cumsum(np.r_[0,np.diff(_x)])/R0
def sway(i):
    t=2*np.pi*i/1800;s=lambda k,p:np.sin(k*t+p);a=.016*s(5,0)+.010*s(9,1.2);b=.022*s(4,.7)+.013*s(7,2.2)
    return np.array([np.cos(a),np.sin(a),1.7+.11*s(4,.3)+.03*s(11,1.),2.2+.09*s(5,1.4),np.cos(b),np.sin(b),.17*s(3,.9)+.03*s(8,.2),.13*s(4,2.1)],'f4')
F='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def layer(rows):
    m=Image.new('L',(W,H_));d=ImageDraw.Draw(m)
    for y,sz,t in rows: d.text((W/2,y),t,font=ImageFont.truetype(F%'Bold',sz),fill=255,anchor='mm')
    return (np.array(m).astype('f4')/255)[...,None]
TXT=layer([(150,66,'Can one marble play'),(228,66,'Ode to Joy?')]);END_T=layer([(188,84,'It did.')])
sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def paint(o,a,k):
    if k<=0: return o
    S=o[80:300].astype('f4');l=S.mean(-1,keepdims=True)/105;q=a[80:300]*k*.95;o[80:300]=(S*(1-q)+np.array([250,240,220],'f4')*np.clip(.55+.45*l,.5,1.02)*q).clip(0,255).astype('u1');return o
def frame(i):
    t=i/60;B,M=state(t);Lib.bars(fp(B),N);o=np.empty((H_,W,3),'u1');Lib.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(M),len(M),fp(sway(i)));o=paint(o,TXT,1-sm((t-3.6)/.5));o=paint(o,END_T,sm((t-TW-.3)/.4))
    s=cv2.resize(o,(W//4,H_//4),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(cv2.subtract(s,(170,170,170,0)),(0,0),7);return cv2.addWeighted(o,1,cv2.resize(g,(W,H_)),.55,0)

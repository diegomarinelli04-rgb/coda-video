from scena import *
from PIL import Image,ImageDraw,ImageFont
import race
H_=race.H;Lib=None
def setup(lib=True):
    global Lib,A,RG,E,TE_,NF,TF,Nn,DA
    if lib:
        Lib=load(course_(),CFG_,False);z=np.load('plate.npz');P=[np.ascontiguousarray(z[k]) for k in z.files];g=[np.ascontiguousarray(a) for a in np.load('g.npz').values()];Lib.setplate(*[fp(a) for a in P],fp(g[0]),fp(g[1]));KEEP.append((P,g));neon(P)
    RG=np.fromfile('ring.bin','i4');Nn=len(RG);A=np.fromfile('out.bin','f4').reshape(-1,Nn+1,3);E=np.fromfile('ev.bin','f4').reshape(-1,6);TE_=E[E[:,1]==4,0];TF=TE_[-1];NF=min(len(A),int((TF+4.3)*60))
def sway(i):
    t=2*np.pi*i/1800;s=lambda k,p:np.sin(k*t+p);a=.016*s(5,0)+.010*s(9,1.2);b=.022*s(4,.7)+.013*s(7,2.2)
    return np.array([np.cos(a),np.sin(a),1.7+.11*s(4,.3)+.03*s(11,1.),2.2+.09*s(5,1.4),np.cos(b),np.sin(b),.17*s(3,.9)+.03*s(8,.2),.13*s(4,2.1)],'f4')
F='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def layer(rows):
    m=Image.new('L',(W,H_));d=ImageDraw.Draw(m)
    for y,sz,t in rows: d.text((W/2,y),t,font=ImageFont.truetype(F%'Bold',sz),fill=255,anchor='mm')
    return (np.array(m).astype('f4')/255)[...,None]
TXT=layer([(160,66,'If it escapes in time,'),(240,66,'2027 is your year')]);ENDT=layer([(190,80,'Happy New Year!')])
def neon(P):
    """numeri accesi sul muro: si sommano alla luce del piatto, solo dove si vede il muro"""
    global NE,A0,AP,YC,YS
    AP=P[0];G=P[2];A0=AP.copy();col=G[:,W//2,1];YC=int(np.argmin(np.abs(np.where(G[:,W//2,2]<.05,col,99)-CY)));YS=(max(0,YC-470),YC+470)
    wall=((G[...,2]<.03)&(np.abs(G[...,5])>.9)).astype('f4')[YS[0]:YS[1]];NE=[]
    for k in list(range(10,0,-1))+[2027]:
        m=Image.new('L',(W,H_));sz=600 if k<2000 else 390;ImageDraw.Draw(m).text((W/2,YC),str(k),font=ImageFont.truetype(F%'Bold',sz),fill=255,anchor='mm');m=np.array(m)[YS[0]:YS[1]].astype('f4')/255
        w=13 if k<2000 else 9;el=lambda q:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*q+1,)*2);tube=np.clip(cv2.GaussianBlur(cv2.dilate(m,el(w//2))-cv2.erode(m,el(w//2)),(0,0),1.1),0,1);core=cv2.GaussianBlur(cv2.dilate(m,el(2))-cv2.erode(m,el(2)),(0,0),1.6)
        q=cv2.resize(tube,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);h=cv2.resize(cv2.GaussianBlur(q,(0,0),5)*.55+cv2.GaussianBlur(q,(0,0),16)*.75+cv2.GaussianBlur(q,(0,0),46)*1.0,(W,m.shape[0]))*np.clip(np.minimum(np.arange(m.shape[0]),np.arange(m.shape[0])[::-1])/230,0,1)[:,None]**1.5
        NE.append((((tube*1.9+h*.62+m*.07)[...,None]*np.array([1.,.47,.10],'f4')+core[...,None]*np.array([2.4,2.,1.35],'f4'))*wall[...,None]).astype('f4'))
def lights(t):
    c=int((TE_<=t).sum());u=t-(TE_[c-1] if c else -9);on=1.
    if u<.5: on=(0 if u<.05 else 1)*(1+1.6*np.exp(-u/.13))*(.45 if .10<u<.14 else 1)
    if c==10: on*=1.25+.12*np.sin(t*7)
    AP[YS[0]:YS[1]]=A0[YS[0]:YS[1]]+NE[c]*(.95*on)
# fuochi d'artificio: scintille con attrito e gravita, si spengono tremolando
_r=np.random.default_rng(27);FW=[]
def fuochi():
    sh=[(.02,None,None,1.25),(.55,250,560,1.),(.86,840,470,1.),(1.22,540,760,1.15),(1.55,190,900,.9),(1.78,880,820,1.),(2.12,420,430,1.1),(2.42,720,640,1.),(2.72,300,700,.9),(2.95,560,520,1.25)]
    for q,(d,x,y,s) in enumerate(sh):
        n=int(210*s);a=_r.uniform(0,2*np.pi,n);v=(520*s*(_r.uniform(.25,1,n)**.45)) if q%3 else 520*s*_r.choice([.55,1.],n)*_r.uniform(.94,1.03,n)
        FW.append((d,x,y,a,v,_r.uniform(.75,1.45,n),[(255,190,80),(255,235,200),(120,190,255),(255,110,120)][q%4],_r.uniform(0,6.28,n)))
fuochi()
def spari(o,t):
    w=t-TF
    if w<0 or w>4.6: return o
    L_=np.zeros((H_,W,3),'u1');any_=0;fl=0.
    for (d,x,y,a,v,l,c,p) in FW:
        u=w-d
        if u<0 or u>1.5: continue
        if x is None:
            b=A[int(TF*60),-1];x=W/2+b[0]*W/5.42;y=YC-(b[1]-CY)*W/5.42
        fl+=np.exp(-u/.10);P=lambda s:(x+np.cos(a)*v*(1-np.exp(-2.6*s))/2.6*1.9,y+np.sin(a)*v*(1-np.exp(-2.6*s))/2.6*1.9+120*s*s)
        X,Y_=P(u);X2,Y2=P(max(0,u-.075));k=np.clip(1-u/l,0,1)**.7*(np.where(u>.5*l,.55+.45*np.sin(u*46+p),1));any_=1
        for q in np.nonzero(k>.03)[0]: h=k[q]*(.55+.45*min(1,u/.25));w0=max(0,1-u/.22);col=[int(min(255,(cc*(1-w0)+255*w0)*h)) for cc in c];cv2.line(L_,(int(X[q]*16),int(Y_[q]*16)),(int(X2[q]*16),int(Y2[q]*16)),col,2 if h<.5 else 3,cv2.LINE_AA,4)
    if not any_: return o
    s=cv2.resize(L_,(W//8,H_//8),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(s,(0,0),3.2);o=cv2.addWeighted(o,1+.10*min(1.5,fl),L_,1,0);return cv2.addWeighted(o,1,cv2.resize(b,(W,H_)),1.15,0)
sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def paint(o,a,k):
    if k<=0: return o
    S=o[80:300].astype('f4');q=a[80:300]*k*.93;o[80:300]=(S*(1-q)+np.array([255,238,205],'f4')*q).clip(0,255).astype('u1');return o
F0=None
def frame(i):
    global F0
    o=scena_(i);r=NF-1-i
    if r<18:
        if F0 is None: F0=scena_(0)
        w=sm((r+1)/19);o=cv2.addWeighted(o,w,F0,1-w,0)
    return o
def scena_(i):
    t=i/60;lights(t);a=A[i];n=Nn+1;M=np.zeros((n,10),'f4');k=(np.arange(n)*2.39996)%6.283
    # rotazione: gira con lo spostamento
    h=(a[:,0]*-1.0/RB*.5+k);c1,s1,c2,s2=np.cos(h),np.sin(h),np.cos(k/2),np.sin(k/2);M[:,:3]=a;M[:,3]=c1*c2;M[:,4]=c1*s2;M[:,5]=s1*s2;M[:,6]=s1*c2;M[:,7]=RB;M[:-1,8]=RG;M[-1,7]=Rb;M[-1,8]=12
    g=np.zeros(n)
    for e in E[(E[:,1]==1)&(E[:,0]<=t)&(E[:,0]>t-1)]:   # il colpo accende le perline vicine e corre lungo l'anello
        u=t-e[0];d=np.hypot(a[:-1,0]-e[3],a[:-1,1]-e[4]);m=RG==int(e[2]);g[:-1]+=m*(1.5*np.exp(-(d/.22)**2)*np.exp(-u/.16)+.9*np.exp(-((d-u*7.5)/.20)**2)*np.exp(-u/.22))
    for r,T in enumerate(TE_):
        u=t-T
        if 0<=u<.9: g[:-1]+=(RG==r)*1.3*np.exp(-u/.22)
    w=t-TF-1.25-(a[:,0]+2.4)*.11
    g+=np.where(w>0,1.0*np.exp(-np.maximum(w,0)/.30)*np.minimum(1,np.maximum(w,0)/.05),0)*(a[:,1]<3);g[-1]=0;M[:,9]=g
    M=np.ascontiguousarray(M);o=np.empty((H_,W,3),'u1');Lib.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(M),n,fp(sway(i)))
    o=spari(o,t);o=paint(o,TXT,1-sm((t-3.6)/.4));o=paint(o,ENDT,sm((t-TF-.5)/.4))
    s=cv2.resize(o,(W//4,H_//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(cv2.subtract(s,(212,212,212,0)),(0,0),6);return cv2.addWeighted(o,1,cv2.resize(b,(W,H_)),.5,0)

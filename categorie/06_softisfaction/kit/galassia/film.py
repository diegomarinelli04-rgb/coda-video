import numpy as np,ctypes as ct,cv2,subprocess,sys,os
from scipy import fft as sf
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;GN=512;C=4.;R=850.;sm=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
PRE=2.6;END=13.5;NF=int(round(END*60));END=NF/60;NP=int(PRE*60)      # il film dura END; la scena parte PRE secondi prima (la si vede dentro il lustrino)
def compile_(): subprocess.run("gcc -O3 -march=native -ffast-math -shared -fPIC g.c -o g.so -lm",shell=True,check=True)
P=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_float));U8=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_uint8));f_=ct.c_float
PAL=np.array([[1.,.56,.13],[1.,.13,.36],[.05,.72,.80],[.42,.17,1.],[.80,.88,1.],[1.,.42,.10],[.08,.32,1.]],'f4')
# gocce: tempo, x, y, colore, raggio finale
DR=[(-1.35,0,-20,0,225),(.42,-210,-340,1,205),(1.35,225,300,2,215),(2.25,200,-400,3,195),(3.05,-240,340,5,190),(3.8,30,40,4,160),(4.55,-60,-590,6,175),(4.75,90,620,1,170),(5.5,-20,10,0,110),(6.75,250,-190,1,125),(7.95,-240,150,2,125)]
TQ=.62;EMI=20.
MPER=250000;FPER=7000
CORE=(12.0)     # inizio tuffo
class Sim:
    def __init__(s):
        s.t=-PRE;g=np.random.default_rng(11);s.g=g;s.w=np.zeros((GN,GN),'f4');k=sf.fftfreq(GN,C)*2*np.pi;kr=sf.rfftfreq(GN,C)*2*np.pi;s.KX,s.KY=np.meshgrid(kr,k);s.K2=s.KX**2+s.KY**2;s.K2[0,0]=1
        a=(np.arange(GN)-GN/2)*C;s.X,s.Y=np.meshgrid(a,a);s.r=np.hypot(s.X,s.Y);s.mask=sm((R-8-s.r)/90).astype('f4');s.ix,s.iy=np.meshgrid(np.arange(GN,dtype='f4'),np.arange(GN,dtype='f4'))
        n=lambda q:(lambda b:b/b.std())(cv2.GaussianBlur(g.normal(size=(GN,GN)).astype('f4'),(0,0),q));s.w+=.45*n(16)+.5*n(7);s.n1=n(5);s.n2=n(10);s.n3=n(22);s.sh=np.ones((GN,GN),'f4')
        def mk(per,lo,hi,p):
            q=dict(x=[],y=[],b=[],c=[])
            for j,(t,x,y,c,rf) in enumerate(DR):
                m=int(per*(rf/190)**2);u=g.random(m);b=t-np.log(1-u*(1-np.exp(-TQ/.2)))*.2;an=g.uniform(0,2*np.pi,m);rr=EMI*np.sqrt(g.random(m));q['x'].append(x+rr*np.cos(an));q['y'].append(y+rr*np.sin(an));q['b'].append(b)
                cc=np.full(m,c);z=g.random(m);cc[z<.10]=4;cc[(z>.94)]=0;q['c'].append(cc)
            z={k:np.ascontiguousarray(np.concatenate(v).astype('u1' if k=='c' else 'f4')) for k,v in q.items()};N=len(z['x']);z['r']=(lo+(hi-lo)*g.random(N)**p).astype('f4');z['d']=g.uniform(-30,30,N).astype('f4');z['ph']=g.uniform(0,2*np.pi,N).astype('f4');z['N']=N;z['df']=np.where(g.random(N)<.13,g.uniform(.8,3.0,N),g.uniform(.12,.42,N)).astype('f4');z['xp']=z['x'].copy();z['yp']=z['y'].copy();return z
        s.m=mk(MPER,.55,.95,1);s.f=mk(FPER,1.5,5.2,2.6)
    def vel(s):
        wh=sf.rfft2(s.w,workers=1);ps=wh/s.K2;ps[0,0]=0;u=sf.irfft2(1j*s.KY*ps,s=(GN,GN)).astype('f4');v=sf.irfft2(-1j*s.KX*ps,s=(GN,GN)).astype('f4');return u,v
    def step(s):
        dt=1/60;t=s.t;u,v=s.vel()
        uu,vv=u*s.mask,v*s.mask
        for j,(tj,x,y,c,rf) in enumerate(DR):
            a=t-tj
            if 0<=a<TQ+.25:
                q=np.pi*rf*rf*np.exp(-a/.2)/.2/(1-np.exp(-TQ/.2));dx,dy=s.X-x,s.Y-y;r2=dx*dx+dy*dy;k=q/(2*np.pi)/np.maximum(r2,(EMI*1.05)**2)*sm((R-s.r)/260);uu=uu+(dx*k).astype('f4');vv=vv+(dy*k).astype('f4')
                r_=np.sqrt(r2);an=np.arctan2(dy,dx);ring=np.exp(-((r_-60-a*230)/45)**2)*np.exp(-a/.25);s.w+=(ring*(np.sin(an*(5+j%3)+j*1.7)*1.0+1.2*s.n1+.8*s.n2)*26*dt).astype('f4')
        s.uv=(uu.astype('f4'),vv.astype('f4'))
        for q in(s.m,s.f): q['xp'][:]=q['x'];q['yp'][:]=q['y'];G.step(P(s.uv[0]),P(s.uv[1]),GN,f_(C),q['N'],P(q['x']),P(q['y']),P(q['b']),f_(t),f_(dt),f_(R-10),P(q['df']),int(round((t+9)*60)))
        s.w=cv2.remap(s.w,s.ix-uu*dt/C,s.iy-vv*dt/C,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        # il liquido prende a girare: la velocita tende alla curva di una galassia
        k=.75*sm((t-2.6)/3.2);V0=400
        if k>0:
            vt=V0*s.r/np.sqrt(s.r**2+130**2)*(.35+.65*np.exp(-(s.r/620)**2))*s.mask;e=np.maximum(s.r,1);tx,ty=-s.Y/e*vt,s.X/e*vt;dvx=(tx-u);dvy=(ty-v)
            c=(np.gradient(dvy,C,axis=1)-np.gradient(dvx,C,axis=0));c=cv2.GaussianBlur(c.astype('f4'),(0,0),9);s.w+=(k*dt*c).astype('f4')
        s.w+=(.35*dt*(s.n3*np.cos(t*.9)+s.n2*np.sin(t*1.3))).astype('f4')
        s.w=(s.w+.10*(cv2.GaussianBlur(s.w,(0,0),1.)-s.w))*(1-.10*dt)*(.9+.1*s.mask)
        # setosita: la mica si orienta con la corrente
        gx=np.gradient(u,axis=1);gy=np.gradient(u,axis=0);hx=np.gradient(v,axis=1);hy=np.gradient(v,axis=0);A=gx-hy;Bb=gy+hx;m=np.sqrt(A*A+Bb*Bb);g_=.5+.5*(A*.6+Bb*.8)/(m+.6);tg=.40+1.25*sm(g_);s.sh=(s.sh*.9+.1*cv2.GaussianBlur(tg.astype('f4'),(0,0),1.6)).astype('f4');s.sh=np.ascontiguousarray(s.sh)
        s.t+=dt
G=None;MIP=[]
def setup():
    global G
    G=ct.CDLL('./g.so');G.tone.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_float,ct.c_uint]
    # tavolo di legno scuro, ciotola di gres nero, liquido blu notte: cotti una volta, 1 px = 2 unita
    n=3300;g=np.random.default_rng(2);a=(np.arange(n)-n/2)*2.;X,Y=np.meshgrid(a.astype('f4'),a.astype('f4'));r=np.hypot(X,Y);nz=lambda sx,sy:(lambda b:b/b.std())(cv2.GaussianBlur(g.normal(size=(n,n)).astype('f4'),(0,0),sigmaX=sx,sigmaY=sy))
    big=cv2.resize((lambda b:b/b.std())(cv2.GaussianBlur(g.normal(size=(330,330)).astype('f4'),(0,0),sigmaX=5,sigmaY=26)),(n,n),interpolation=cv2.INTER_CUBIC)
    gr=nz(1.2,60);f2=nz(.8,14);pl=np.floor((X+5000)/760);tone=np.random.default_rng(4).uniform(.75,1.2,40)[pl.astype(int)];rgs=.5+.5*np.sin(X/26+big*3.2+pl*9)
    wd=(np.stack([.062*np.ones_like(X),.040*np.ones_like(X),.029*np.ones_like(X)],-1)*(tone*(.74+.26*rgs+.09*gr+.06*f2))[...,None]).astype('f4');ga=np.abs((X+5000)/760-np.round((X+5000)/760))*760;wd*=(.15+.85*sm((ga-2)/7))[...,None]
    li=np.exp(-(((X+1500)**2+(Y+1900)**2)/(2*2300**2)));sh=1-.88*sm(1-(np.hypot(X-170,Y-200)-R-70)/420);wd*=((.25+1.7*li)*sh)[...,None]
    RO=R+92;q=(r-(R+RO)/2)/((RO-R)/2);nx=X/np.maximum(r,1);ny=Y/np.maximum(r,1);k=np.clip(q,-1,1);nz_=np.sqrt(1-.92*k*k);Nx,Ny=nx*k*.96,ny*k*.96;L=np.array([-.52,-.60,.61]);df=np.clip(Nx*L[0]+Ny*L[1]+nz_*L[2],0,1);hx,hy,hz=L[0],L[1],L[2]+1;hl=np.sqrt(hx*hx+hy*hy+hz*hz);sp=np.clip((Nx*hx+Ny*hy+nz_*hz)/hl,0,1);spk=nz(1.1,1.1)
    rim=(np.stack([.030*np.ones_like(X),.032*np.ones_like(X),.040*np.ones_like(X)],-1)*(.35+1.5*df)[...,None]*(1+.22*np.clip(spk,-2,2))[...,None]+(1.25*sp**60+.11*sp**9)[...,None]*np.array([1,.97,.92]))
    d=np.clip(r/R,0,1);liq=np.stack([.006+.004*(1-d),.009+.008*(1-d),.024+.022*(1-d)],-1)*(1-.65*sm((r-R+110)/110))[...,None]
    e=sm((r-R)/3+.5)[...,None];e2=sm((r-RO)/3+.5)[...,None];im=(liq*(1-e)+rim*e)*(1-e2)+wd*e2;MIP.append(im.astype('f4'))
    while MIP[-1].shape[0]>300: MIP.append(cv2.resize(MIP[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
Z0T=np.linspace(-PRE,END,4000)
ZI=.60;TD=END-2.75;RATE=3.15    # da TD la camera si tuffa; RATE = velocita dello zoom a fine film (e a inizio film, che e' lo stesso istante)
def lz(t):   # logaritmo dello zoom "di scena": 0 = inquadratura normale
    a=0.
    if t<0: a=-RATE*ZI/2+RATE*t
    elif t<ZI: a=-RATE*ZI*(1-t/ZI)**2/2
    b=.10*sm((t-.6)/9.)
    if t>TD:
        u=t-TD;ac=1.45;b+=RATE*(u*u/(2*ac) if u<ac else u-ac/2)*1.0
    return a+b
LEND=lz(END);HEXR=1290.
class Film:
    def __init__(s,tgt): s.tgt=tgt;s.B=np.zeros((H,W,3),'f4')
    def scene(s,S,t,cam,cp,box,skip=-1):
        B=np.zeros((H,W,3),'f4');bx=np.array(box,'f4')
        for q_ in range(4 if abs(np.log(cam[2]/cp[2]))>.012 else 1):   # base con mosso dello zoom
            f=q_/4*.5;z=cam[2]**(1-f)*cp[2]**f;lv=int(np.clip(np.floor(np.log2(max(.5/z,1))+.35),0,len(MIP)-1));M=MIP[lv];sc=.5/2**lv;x0,y0,x1,y1=[int(v) for v in(max(box[0],0),max(box[1],0),min(box[2],W),min(box[3],H))]
            A=np.array([[sc/z,0,(cam[0]+(x0+.5-cam[3])/z)*sc+M.shape[1]/2-.5],[0,sc/z,(cam[1]+(y0+.5-cam[4])/z)*sc+M.shape[0]/2-.5]]);B[y0:y1,x0:x1]+=cv2.warpAffine(M,A,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
        B/=q_+1;a=[np.array(v,'f4') for v in(cam,cp)];boost=1+.0*cam[2]
        for q,k,g in((S.m,0,.105),(S.f,1,.62)):
            G.draw(P(B),W,H,q['N'],P(q['x']),P(q['y']),P(q['xp']),P(q['yp']),P(q['d']),P(q['r']),P(q['ph']),P(q['b']),U8(q['c']),P(PAL),P(S.sh),GN,f_(C),f_(t),P(a[0]),P(a[1]),k,f_(g),skip if k else -1,P(bx))
        if cam[2]<6:
            dr=np.array([(x,y,t-tj) for tj,x,y,_,_ in DR],'f4');G.surf(P(B),W,H,P(a[0]),f_(R),P(dr),len(dr),f_(t),P(bx))
        for tj,x,y,c,rf in DR:     # la goccia che scende verso il liquido
            u=tj-t
            if 0<u<.30:
                s_=cam[2]*(1+5.5*u*u*3+1.2*u);px,py=(x-cam[0])*cam[2]+cam[3],(y-cam[1]-240*u*u*3)*cam[2]+cam[4];rr=24*s_;bl=1.2+60*u*cam[2];x0,x1,y0,y1=[int(v) for v in(max(px-rr-3*bl,0),min(px+rr+3*bl,W),max(py-rr-3*bl,0),min(py+rr+3*bl,H))]
                if x1-x0<3 or y1-y0<3: continue
                yy,xx=np.mgrid[y0:y1,x0:x1]+.5;ux,uy=(xx-px)/rr,(yy-py)/rr;d=np.sqrt(ux*ux+uy*uy);m=np.clip((1-d)*rr/bl+.5,0,1);m=m*m*(3-2*m);nz=np.sqrt(np.clip(1-d*d,0,1));df=.25+.9*np.clip(-.5*ux-.6*uy+.6*nz,0,1);hl=np.exp(-((ux+.38)**2+(uy+.42)**2)/.035)*1.6+.35*sm((d-.7)/.3)
                col=PAL[c][None,None]*df[...,None]*1.1+hl[...,None];a_=(sm((.30-u)/.10)*m)[...,None];B[y0:y1,x0:x1]=B[y0:y1,x0:x1]*(1-a_)+col.astype('f4')*a_
        return B
    def cams(s,S,t):
        f=S.f;i=s.tgt;w=float(sm((t-(TD-2.6))/3.2));sw=np.array([10*np.sin(t*.7),8*np.sin(t*.53+1)])*(1-w)*sm(t/2)
        c=lambda x,y,tt:[x*w+sw[0],y*w+sw[1],float(np.exp(lz(tt))),W/2,H/2];return c(f['x'][i],f['y'][i],t),c(f['xp'][i],f['yp'][i],t-1/60)
    def frame(s,S,S2,t):
        i=s.tgt;dt0=None
        if S2 is not None: dt0=S.f['d'];off=float(dt0[i]);
        cam,cp=s.cams(S,t);w=float(sm((t-(TD-1.2))/2.0));o=[S.m['d'],S.f['d']];tz=float(S.f['d'][i])*w;S.m['d']=o[0]-tz;S.f['d']=o[1]-np.float32(tz)
        B=s.scene(S,t,cam,cp,(0,0,W,H),skip=i if S2 is not None else -1);S.m['d'],S.f['d']=o
        if S2 is not None:
            k=float(np.exp(lz(t)-LEND));hr=HEXR*k     # raggio del lustrino sullo schermo
            if hr>1.2:
                an=.35*(1-k)**1.5+np.pi/2*0;ax=(t-END)*0;yy,xx=np.mgrid[0:H,0:W].astype('f4');u,v=xx+.5-W/2,yy+.5-H/2;ca,sa=np.cos(an),np.sin(an);fx=1-.25*(1-k)**3;a1=(u*ca+v*sa)/fx;b1=-u*sa+v*ca;h=np.maximum(np.abs(b1)*.8660254+np.abs(a1)*.5,np.abs(a1));m=np.clip(hr*.8660254-h+.5,0,1)
                b=hr+3;box=(W/2-b,H/2-b,W/2+b,H/2+b);t2=t-END;z=float(np.exp(lz(t2)));z1=float(np.exp(lz(t2-1/60)));B2=s.scene(S2,t2,[0,0,z,W/2,H/2],[0,0,z1,W/2,H/2],box)
                mir=float(sm((hr-22)/110));ed=np.clip((hr*.8660254-h)/(.018*hr+1.5),0,1);g_=(a1*.5+b1*.8)/hr;tint=np.stack([.95+.5*g_,.62+.35*g_,.28-.2*g_],-1)*(.75*(1-mir)+.0);rimc=(1-ed)[...,None]*np.array([1.1,.80,.45])*.9*(1-k)
                fl=tint+B2*mir+rimc;B=B*(1-m[...,None])+fl.astype('f4')*m[...,None]
        # alone delle luci
        lo=cv2.resize(B,(W//4,H//4),interpolation=cv2.INTER_AREA);hi=np.maximum(lo-.55,0);hi=np.minimum(hi,6);gl=.10*cv2.GaussianBlur(hi,(0,0),2.2)+.10*cv2.GaussianBlur(hi,(0,0),9)+.05*cv2.GaussianBlur(lo,(0,0),34);B=B+cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR);B=np.ascontiguousarray(B.astype('f4')*VIG)
        out=np.empty((H,W,3),'u1');G.tone(B.ctypes.data,W*H,out.ctypes.data,1.25,int((t+5)*60));return paint(out,TXT,min(sm((t-.35)/.4),1-sm((t-3.4)/.5)))
yy,xx=np.mgrid[0:H,0:W];VIG=(1-.30*sm((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.32)/.42))[...,None].astype('f4');del xx,yy
FN='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def layer(rows):
    m=Image.new('L',(W,H));d=ImageDraw.Draw(m)
    for y,s,t in rows: d.text((W/2,y),t,font=ImageFont.truetype(FN%'Bold',s),fill=255,anchor='mm')
    a=np.array(m).astype('f4')/255;return a[...,None],cv2.GaussianBlur(a,(0,0),10)[...,None]
TXT=layer([(190,72,'Every drop'),(276,72,'is a galaxy')])
def paint(o,a,k):
    if k<=0: return o
    m,s=a;S_=o[80:380].astype('f4');S_*=1-.45*np.clip(s[80:380]*1.5,0,1)*k;q=m[80:380]*k;o[80:380]=(S_*(1-q)+np.array([255,248,238],'f4')*q).clip(0,255).astype('u1');return o
def pick(S):   # il lustrino in cui si entra: a meta braccio, in un punto non affollato
    f=S.f;r=np.hypot(f['x'],f['y']);ok=np.where((np.abs(r-215)<45)&(f['c']==0)&(np.abs(f['d'])<16)&(f['d']>4)&(f['r']>2.2))[0];return int(ok[np.argmax(f['r'][ok])])
def target():
    if os.path.exists('tgt.txt'): return int(open('tgt.txt').read())
    S=Sim()
    while S.t<TD: S.step()
    i=pick(S);open('tgt.txt','w').write(str(i));return i
def run(want,out):   # want: insieme di fotogrammi da disegnare
    fm=Film(target());S=Sim();S2=None;last=max(want)
    for _ in range(NP): S.step()
    for i in range(last+1):
        t=i/60
        if i>=NF-NP:
            if S2 is None: S2=Sim()
            S2.step()
        S.step()
        if i in want: out(i,fm.frame(S,S2,t))

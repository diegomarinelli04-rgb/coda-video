from scena import *
from PIL import Image,ImageDraw,ImageFont
import race
H_=race.H;A=None;Lib=None
rngc=np.random.default_rng(3)
def setup():
    global Lib,A,C_,IN,FX,NF,TF
    Lib=load(course_(),CFG_,False);z=np.load('plate.npz');P=[np.ascontiguousarray(z[k]) for k in z.files];g=[np.ascontiguousarray(a) for a in np.load('g.npz').values()];Lib.setplate(*[fp(a) for a in P],fp(g[0]),fp(g[1]));KEEP.append((P,g))
    A=np.fromfile('out.bin','f4').reshape(-1,N,3);B=A[-1,:,:2];top=np.sort(B[:,1])[-12];cy=(Y0+top)/2-.02
    th=np.linspace(0,2*np.pi,400);hx=16*np.sin(th)**3;hy=13*np.cos(th)-5*np.cos(2*th)-2*np.cos(3*th)-np.cos(4*th);k=3.36/32;hy=(hy+2.5)*k*1.10;hx=hx*k
    x=B[:,0];y=B[:,1]-cy;pol=np.stack([hx,hy],1).astype('f4');IN=np.array([cv2.pointPolygonTest(pol,(float(p),float(q)),False)>=0 for p,q in zip(x,y)])
    u=(y-y[IN].min())/(np.ptp(y[IN])+1e-6);C_=np.where(IN,1+np.clip((u*6).astype(int),0,5),0)
    d=np.hypot(B[:,0],B[:,1]-cy);FX=d;TF=DUR+1.75;FR=int((TF+2.6)*60)
    if len(A)<FR: A=np.concatenate([A,np.repeat(A[-1:],FR-len(A),0)])
    NF=FR
def sway(i):
    t=2*np.pi*i/1800;s=lambda k,p:np.sin(k*t+p);a=.016*s(5,0)+.010*s(9,1.2);b=.022*s(4,.7)+.013*s(7,2.2)
    return np.array([np.cos(a),np.sin(a),1.7+.11*s(4,.3)+.03*s(11,1.),2.2+.09*s(5,1.4),np.cos(b),np.sin(b),.17*s(3,.9)+.03*s(8,.2),.13*s(4,2.1)],'f4')
F='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def layer(rows):
    m=Image.new('L',(W,H_));d=ImageDraw.Draw(m)
    for y,sz,t in rows: d.text((W/2,y),t,font=ImageFont.truetype(F%'Bold',sz),fill=255,anchor='mm')
    return (np.array(m).astype('f4')/255)[...,None]
TXT=layer([(150,66,'Guess the picture'),(228,66,'before it’s done')]);END_T=layer([(188,84,'Did you get it?')])
sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def paint(o,a,k):
    if k<=0: return o
    S=o[80:300].astype('f4');q=a[80:300]*k*.92;o[80:300]=(S*(1-q)+np.array([58,40,26],'f4')*q).clip(0,255).astype('u1');return o
def frame(i):
    t=i/60;a=A[i];k=(a[:,1]>-1)&(a[:,1]<9.6);n=int(k.sum());M=np.zeros((n,10),'f4');a=a[k];h=a[:,2]/2;ph=(np.arange(N)[k]*2.39996)%6.283
    # rotazione: giro nel piano dopo un'inclinazione casuale
    c1,s1,c2,s2=np.cos(h),np.sin(h),np.cos(ph/2),np.sin(ph/2);M[:,0]=a[:,0];M[:,1]=a[:,1];M[:,2]=R+.012;M[:,3]=c1*c2;M[:,4]=c1*s2;M[:,5]=s1*s2;M[:,6]=s1*c2;M[:,7]=R;M[:,8]=C_[k]
    w=t-TF-FX[k]*.16;g=np.where(w>0,np.exp(-np.maximum(w,0)/.35)*np.minimum(1,np.maximum(w,0)/.05),0);g+=.42*sm((t-TF-.5)/.5)*(.8+.2*np.sin((t-TF)*5));M[:,9]=np.where(IN[k],g,g*.12)
    M=np.ascontiguousarray(M);o=np.empty((H_,W,3),'u1');Lib.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(M),n,fp(sway(i)));o=paint(o,TXT,1-sm((t-TF+.5)/.4));o=paint(o,END_T,sm((t-TF-.25)/.4))
    s=cv2.resize(o,(W//4,H_//4),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(cv2.subtract(s,(205,205,205,0)),(0,0),6);return cv2.addWeighted(o,1,cv2.resize(g,(W,H_)),.5,0)

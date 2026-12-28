from scena import *
from PIL import Image,ImageDraw,ImageFont
import race
H_=race.H;Lib=None
def setup(lib=True):
    global Lib,A,RG,E,TE_,NF,TF,Nn,DA
    if lib:
        Lib=load(course_(),CFG_,False);z=np.load('plate.npz');P=[np.ascontiguousarray(z[k]) for k in z.files];g=[np.ascontiguousarray(a) for a in np.load('g.npz').values()];Lib.setplate(*[fp(a) for a in P],fp(g[0]),fp(g[1]));KEEP.append((P,g))
    RG=np.fromfile('ring.bin','i4');Nn=len(RG);A=np.fromfile('out.bin','f4').reshape(-1,Nn+1,3);E=np.fromfile('ev.bin','f4').reshape(-1,6);TE_=E[E[:,1]==4,0];TF=TE_[-1];NF=min(len(A),int((TF+3.6)*60))
def sway(i):
    t=2*np.pi*i/1800;s=lambda k,p:np.sin(k*t+p);a=.016*s(5,0)+.010*s(9,1.2);b=.022*s(4,.7)+.013*s(7,2.2)
    return np.array([np.cos(a),np.sin(a),1.7+.11*s(4,.3)+.03*s(11,1.),2.2+.09*s(5,1.4),np.cos(b),np.sin(b),.17*s(3,.9)+.03*s(8,.2),.13*s(4,2.1)],'f4')
F='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def layer(rows):
    m=Image.new('L',(W,H_));d=ImageDraw.Draw(m)
    for y,sz,t in rows: d.text((W/2,y),t,font=ImageFont.truetype(F%'Bold',sz),fill=255,anchor='mm')
    return (np.array(m).astype('f4')/255)[...,None]
TXT=layer([(160,68,'Can it escape'),(240,68,'12 rings of glass?')]);CNT=[layer([(200,92,f'{k} left')]) for k in range(12,0,-1)]+[layer([(200,92,'Free.')])]
sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def paint(o,a,k):
    if k<=0: return o
    S=o[80:300].astype('f4');q=a[80:300]*k*.93;o[80:300]=(S*(1-q)+np.array([24,44,60],'f4')*q).clip(0,255).astype('u1');return o
def frame(i):
    t=i/60;a=A[i];n=Nn+1;M=np.zeros((n,10),'f4');k=(np.arange(n)*2.39996)%6.283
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
    I=2.9;o=paint(o,TXT,1-sm((t-I)/.3))
    c=int((TE_<=t).sum())
    if t>I+.2: o=paint(o,CNT[c],sm((t-I-.2)/.3))
    s=cv2.resize(o,(W//4,H_//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(cv2.subtract(s,(212,212,212,0)),(0,0),6);return cv2.addWeighted(o,1,cv2.resize(b,(W,H_)),.5,0)

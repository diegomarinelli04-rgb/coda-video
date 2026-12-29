import importlib,json
from race import *
from PIL import Image,ImageDraw,ImageFont
J=json.load(open('job.json'));CFG_=dict(CFG);CFG_.update(J.get('cfg',{}));T_=course() if J['course']=='mano' else gen(int(J['course']))
GATE=J['gate'];NF=J['frames'];FIN=J['fin'];WIN=J['win'];z=np.load('plate.npz');PA=[np.ascontiguousarray(z[k]) for k in z.files[:4]];PB=[np.ascontiguousarray(z[k]) for k in z.files[4:]]
L=load(T_,CFG_,False);g1,g2=[np.ascontiguousarray(a.astype('f4')/65535) for a in np.load('g16.npz').values()];GF=int(GATE*60);cur=None;MIX=[a.copy() for a in PB]
def plate(i):
    global cur
    k=0. if i<GF-6 else 1. if i>=GF else (i-GF+6)/6
    if k==cur: return
    cur=k;P=PA if k==0 else PB
    if 0<k<1: MIX[0][:]=PA[0]*(1-k)+PB[0]*k;MIX[1][:]=PA[1]*(1-k)+PB[1]*k;P=MIX
    L.setplate(*[fp(a) for a in P],fp(g1),fp(g2))
A=np.fromfile('pos.bin','f4').reshape(-1,3,8)
c=np.abs(1/PB[3]-1/float(np.median(PB[3])))*float(np.median(PB[3]))
def sway(i):
    t=2*np.pi*i/1800;s=lambda k,p:np.sin(k*t+p);a=.016*s(5,0)+.010*s(9,1.2)+.006*s(16,2.);b=.022*s(4,.7)+.013*s(7,2.2);gu=.6+.4*s(2,.4)
    return np.array([np.cos(a),np.sin(a),J.get('gx',0)+.11*s(4,.3)+.05*gu*s(11,1.),J.get('gy',0)+.09*s(5,1.4)+.04*gu*s(13,0),np.cos(b),np.sin(b),.17*s(3,.9)+.06*gu*s(8,.2),.13*s(4,2.1)+.05*gu*s(9,.5)],'f4')
F='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf';INK=(64,40,28);COL=[(205,38,34),(30,82,205),(28,140,62)];NAME=['RED','BLUE','GREEN']
def layer(rows):   # scritte dipinte sul muro
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    for y,sz,parts in rows:
        f=ImageFont.truetype(F%'Bold',sz);w=sum(d.textlength(t,font=f) for t,_ in parts);x=(W-w)/2
        for t,co in parts: d.text((x,y),t,font=f,fill=co+(255,),anchor='lm');x+=d.textlength(t,font=f)
    a=np.array(im);return a[...,:3].astype('f4')/255,(a[...,3:].astype('f4')/255)
TY=J.get('ty',150)
INTRO=layer([(TY,78,[('PICK YOUR MARBLE',INK)]),(TY+82,50,[('RED',COL[0]),(',  ',INK),('BLUE',COL[1]),('  or  ',INK),('GREEN',COL[2]),('?',INK)])])
END=layer([(TY+20,104,[(NAME[WIN],COL[WIN]),(' WINS!',INK)]),(TY+108,46,[('Did you pick it?',INK)])])
def paint(o,ly,k):
    if k<=0: return o
    c,a=ly;y0,y1=max(0,TY-90),TY+180;S=o[y0:y1].astype('f4')/255;lum=S.mean(-1,keepdims=True);sh=np.clip(lum/.72,.35,1.15);a=a[y0:y1]*k*.93;o[y0:y1]=(np.clip(S*(1-a)+c[y0:y1]*sh*a,0,1)*255+.5).astype('u1');return o
sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def frame(i):
    plate(i);m=np.zeros((3,10),'f4');a=A[min(i,len(A)-1)];m[:,:7]=a[:,:7];m[:,7]=R_;m[:,8]=[0,1,2];m[:,9]=2;o=np.empty((H,W,3),'u1');L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(m),3,fp(sway(i)));t=i/60
    o=paint(o,INTRO,1-sm((t-GATE-1.7)/.5));o=paint(o,END,sm((t-FIN-.25)/.35))
    s=cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(cv2.subtract(s,(200,200,200,0)),(0,0),5);return cv2.addWeighted(o,1,cv2.resize(g,(W,H)),.25,0)

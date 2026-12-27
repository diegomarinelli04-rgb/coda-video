from lib import *
NF=2161;_A=np.fromfile('pos.bin','f4').reshape(-1,64,10);PRE,A=_A[:173],_A[173:173+NF]
B=np.zeros((NF,128,10),'f4');B[:,:64]=A;B[NF-173:,64:]=PRE;B=np.ascontiguousarray(B)
def sway(i):
    t=2*np.pi*i/NF;s=lambda k,p:np.sin(k*t+p)
    a=.016*s(5,0)+.010*s(9,1.2)+.006*s(16,2.);b=.022*s(4,.7)+.013*s(7,2.2);gu=.6+.4*s(2,.4)
    return np.array([np.cos(a),np.sin(a),.11*s(4,.3)+.05*gu*s(11,1.),.09*s(5,1.4)+.04*gu*s(13,0),np.cos(b),np.sin(b),.17*s(3,.9)+.06*gu*s(8,.2),.13*s(4,2.1)+.05*gu*s(9,.5)],'f4')
def frame(i):
    o=np.empty((H,W,3),'u1');L.render(o.ctypes.data_as(ct.POINTER(ct.c_uint8)),fp(B[i]),128,fp(sway(i)))
    s=cv2.resize(o,(W//2,H//2),interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.GaussianBlur(s,(0,0),3.2),(W,H),interpolation=cv2.INTER_LINEAR);o=cv2.blendLinear(b,o,lib_CO,1-lib_CO)
    # alone morbido delle alte luci
    g=cv2.resize(s,(W//8,H//8),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(cv2.subtract(g,(188,188,188,0)),(0,0),5);return cv2.addWeighted(o,1,cv2.resize(g,(W,H)),.35,0)
import lib;lib.setup();lib_CO=lib.CO

import sys,time;from lib import *
ims=[]
for f in sys.argv[2:]:
    i=int(float(f)*60) if float(f)>=0 else T2+int(-float(f)*60);t=time.time();o=frame(min(i,NF-1));print(f,int(M[min(i,NF-1),1]),round(time.time()-t,3));ims.append(o)
a=np.hstack(ims);cv2.imwrite(sys.argv[1],a[...,::-1]);cv2.imwrite('s_'+sys.argv[1],cv2.resize(a,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA)[...,::-1])

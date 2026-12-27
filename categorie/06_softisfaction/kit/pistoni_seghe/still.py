import sys,time;from lib import *
ims=[]
for f in sys.argv[2:]:
    i=int(float(f)*60) if float(f)>=0 else T2+int(-float(f)*60)
    t=time.time();o=frame(min(i,NF-1));print(f,i,M[i,1],round(time.time()-t,3));ims.append(o)
cv2.imwrite(sys.argv[1],np.hstack(ims)[...,::-1])

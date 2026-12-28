import sys;from film import *
setup();o=[]
for t in sys.argv[2:]: o.append(cv2.resize(frame(int(float(t)*60))[...,::-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.concatenate(o,1),[1,90])

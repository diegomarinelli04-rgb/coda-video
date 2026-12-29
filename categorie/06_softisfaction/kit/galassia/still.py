import sys;from film import *
compile_();setup();L=[];ts=[float(a) for a in sys.argv[2:]];run({min(int(t*60),NF-1) for t in ts},lambda i,f:L.append(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA)))
cv2.imwrite(sys.argv[1],np.hstack(L)[...,::-1],[1,92])

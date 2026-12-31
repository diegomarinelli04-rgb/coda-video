import sys,time;from lib import *
z=time.time();I=[frame(min(NF-1,int(float(a)*60))) for a in sys.argv[2:]];print(NF/60,(time.time()-z)/len(I));cv2.imwrite(sys.argv[1],cv2.resize(np.hstack(I),None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA)[...,::-1],[1,93])

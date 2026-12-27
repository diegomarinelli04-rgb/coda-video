import sys;from film import *
import time
t=time.time();F=[frame(int(a)) for a in sys.argv[1:]];print((time.time()-t)/len(F));cv2.imwrite('t.jpg',np.hstack(F)[...,::-1])

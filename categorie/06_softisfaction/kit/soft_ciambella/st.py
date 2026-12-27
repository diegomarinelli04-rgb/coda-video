import sys;from film import *
setup(144);print(N,N/60,ST);im=[frame(int(i)) for i in sys.argv[1:]]
k=len(im)//2;cv2.imwrite('ts.jpg',cv2.resize(np.vstack([np.hstack(im[:k]),np.hstack(im[k:])]),None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA)[...,::-1])

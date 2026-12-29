import sys;from film import *
compile_();setup();L=[];n=len(sys.argv)
for a in sys.argv[2:]:
    f=draw(int(round(float(a)*60)));cv2.imwrite(f'f_{a}.png',f[...,::-1]);L.append(cv2.resize(f,(432,768),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(L)[...,::-1],[1,93])

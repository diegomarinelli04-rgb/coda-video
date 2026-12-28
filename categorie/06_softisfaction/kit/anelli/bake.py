from film import *
compile_(CFG_);import sys;ns=int(sys.argv[1]);t=course_();L=load(t,CFG_,False);H=race.H
ind,=par(lambda a,b,o:L.indirect(a,b,ns,fp(o[0])),[(H//2,W//2,8)],H//2);d=ind[...,:3].copy()
for _ in range(3): d=cv2.bilateralFilter(d,9,.10,3)
ind[...,:3]=d;ind=np.ascontiguousarray(ind);np.savez('plate.npz',*par(lambda a,b,o:L.plate(a,b,fp(ind),*[fp(x) for x in o]),[(H,W,3),(H,W,3),(H,W,6),(H,W)],H))

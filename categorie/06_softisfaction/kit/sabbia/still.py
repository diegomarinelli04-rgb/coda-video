import sys,time;from film import *
compile_();setup();w=sorted(int(float(t)*60) for t in sys.argv[2:]);o=[];t0=time.time()
for i in range(max(w)+1):
    if i in w: o.append(draw(i)[...,::-1])
    step(i)
print(time.time()-t0);cv2.imwrite(sys.argv[1],np.concatenate([cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for a in o],1),[1,90]);cv2.imwrite('z.jpg',np.concatenate([o[-2][700:1300,240:1040],o[-1][700:1300,240:1040]],0),[1,92])

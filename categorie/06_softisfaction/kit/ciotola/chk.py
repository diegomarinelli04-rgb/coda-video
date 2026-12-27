import numpy as np,sys
A=np.fromfile('pos.bin','f4').reshape(-1,64,10);n=(A[...,7]>0).sum(1);l=np.nonzero(n)[0][-1]-173;E=np.fromfile('ev.bin','f4').reshape(-1,7);h=E[E[:,1]==3][:,0]*1.2;r=np.hypot(A[...,0],A[...,2]);v=A[...,7]>0
out=(v&(r>1.93)&(A[...,2]>-.75)).any(0).sum()
print(l,'seme',sys.argv[1],'fuori',out,'prima',round(float(h[0]),1),'ultime',np.round(h[-3:],1).tolist(),'urti',(E[:,1]==2).sum())

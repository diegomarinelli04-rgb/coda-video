from scena import *
best=None
for s in range(1,41):
    import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()): simula(s)
    a=np.fromfile('out.bin','f4').reshape(-1,N,3);b=a[-1];y=np.sort(b[:,1]);mv=np.abs(a[-1]-a[-20])[:,:2].max()
    # livello della superficie per colonne
    c=[b[np.abs(b[:,0]-x)<.2,1].max() for x in np.linspace(-1.9,1.9,10)];sc=np.ptp(c)+5*mv+(3 if y[-1]>6.55 else 0)
    if best is None or sc<best[0]: best=(sc,s,y[-1],mv,np.ptp(c));print(best)
simula(best[1])

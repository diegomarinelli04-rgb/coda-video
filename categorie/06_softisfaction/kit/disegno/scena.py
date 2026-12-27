from race import *
R=.0975;N=530;DUR=13.2;X0,X1,Y0=-2.13,2.13,1.42;YT=7.55
PEGS=[(x,y,.042) for k,y in enumerate((6.75,7.20)) for x in np.arange(-1.55 if k%2==0 else -1.24,1.6,.62)]
CFG_=dict(CFG);CFG_.update(eye=(0,11.6,14.6),tgt=(0,4.95,.2),wid=5.0,wall=(0xE4D6BE,0xD3C2A6),wood=0,sun=(-.6,1.05,.95))
def course_():
    t=Track();D=.34;t.box(0,Y0-.07,0,2.27,.07,0,D,0,.03);t.box(X0-.07,(Y0+YT)/2-.03,np.pi/2,(YT-Y0)/2+.11,.07,0,D,0,.03);t.box(X1+.07,(Y0+YT)/2-.03,np.pi/2,(YT-Y0)/2+.11,.07,0,D,0,.03)
    for p in PEGS: t.P.append(('c',p[0],p[1],p[2],0,.30,.02,3))
    return t
def simula(seed):
    with open('pegs.bin','wb') as f: f.write(np.int32(len(PEGS)).tobytes()+np.array(PEGS,'f4').tobytes()+np.array([X0,X1,Y0,YT],'f4').tobytes())
    print(subprocess.run(f'./sim {seed} {N} {DUR} {R} out.bin ev.bin',shell=True,capture_output=True,text=True).stdout)
if __name__=='__main__': simula(int(sys.argv[1]) if len(sys.argv)>1 else 1)

"""python3 make.py <mano|numero> <uscita.mp4> [cfg json]   -> pista, gara migliore, cottura, render, suoni"""
import sys,json,subprocess,os
from race import *;from pick import best
subprocess.run('gcc -O3 -march=native -ffast-math sim.c -o sim -lm 2>/dev/null',shell=True,check=True);cr,out=sys.argv[1],sys.argv[2];ex=json.loads(sys.argv[3]) if len(sys.argv)>3 else {};C=dict(CFG);C.update(ex.get('cfg',{}));t=course() if cr=='mano' else gen(int(cr));build(t,C);GATE=ex.get('gate',.35)   # il cancelletto si apre subito: con 3,2 s fermi la gente andava via
R,bad=best(ex.get('n',500),GATE);print('gare buone',len(R),bad);r=R[ex.get('k',0)];print(r);sc,seed,win,fin,arr,chg,fr=r;end=max([fin]+[a for a in arr if a<fin+4]);NF=int((max(fin+2.8,end+1.8))*60)
json.dump(dict(course=cr,cfg=ex.get('cfg',{}),gate=GATE,frames=NF,fin=fin,win=win,seed=seed,**{k:ex[k] for k in('gx','gy','ty') if k in ex}),open('job.json','w'));subprocess.run(f'./sim {seed} {GATE} pos.bin ev.bin',shell=True,check=True)
compile_(C)
if not ex.get('nobake'): bake(t,C,ex.get('ns',49))
if ex.get('still'):
    subprocess.run([sys.executable,'-c',"from film import *;import cv2,numpy as np;cv2.imwrite('t.jpg',np.hstack([frame(i) for i in (20,int((GATE+2.5)*60),int((GATE+7)*60),int((FIN+1.2)*60))])[...,::-1])"],check=True);sys.exit()
subprocess.run([sys.executable,'audio.py'],check=True);h=int(NF*.5);p=[subprocess.Popen([sys.executable,'seg.py',str(a),str(b),n]) for a,b,n in((0,h,'s0'),(h,NF,'s1'))]
assert all(q.wait()==0 for q in p);open('l.txt','w').write("file s0.mp4\nfile s1.mp4\n");subprocess.run(f"ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart {out}",shell=True,check=True);print(out,NF/60)

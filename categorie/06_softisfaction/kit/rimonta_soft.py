import subprocess,numpy as np,cv2,wave
D='/mnt/user-data/outputs/';K=10
def rim(src,seg,out,loop):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',D+src,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout;A=np.frombuffer(raw,'f4').reshape(-1,2)
    # ogni pezzo si dissolve nel successivo per K fotogrammi
    pos=[];t=0
    for a,b in seg: pos.append(t);t+=b-a-K
    n=t+(0 if loop else K);X=np.zeros(((n+K)*800+30000,2),'f4')
    for (a,b),q in zip(seg,pos):
        L=(b-a)*800;x=A[a*800:b*800+9600].copy();x[:240]*=np.linspace(0,1,240)[:,None];g=len(x)-L+K*800;x[-g:]*=np.linspace(1,0,g)[:,None]**1.5;X[q*800:q*800+len(x)]+=x
    X=X[:n*800];X[-1500:]*=np.linspace(1,0,1500)[:,None];w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(X,-1,1)*32767).astype('<i2').tobytes());w.close()
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -i a.wav -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart {out}'.split(),stdin=subprocess.PIPE)
    dec=lambda a,b:subprocess.Popen(f'ffmpeg -loglevel error -i {D+src} -vf trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -'.split(),stdout=subprocess.PIPE).stdout
    rd=lambda s:np.frombuffer(s.read(1080*1920*3),'u1').reshape(1920,1080,3)
    first=None;tail=[]
    for j,(a,b) in enumerate(seg):
        s=dec(a,b)
        for i in range(b-a):
            f=rd(s)
            if j==0 and i<K and loop: first=(first or [])+[f]
            if i<K and tail: w=(i+1)/(K+1);f=cv2.addWeighted(tail[i],1-w,f,w,0)
            elif i<K and j==0 and loop: continue        # i primi K del giro si vedono alla fine, dissolti con la coda
            if i>=b-a-K: tail=[] if i==b-a-K else tail;tail.append(f);continue
            p.stdin.write(f.tobytes())
    for i,f in enumerate(tail):
        if loop: w=(i+1)/(K+1);f=cv2.addWeighted(f,1-w,first[i],w,0)
        p.stdin.write(f.tobytes())
    p.stdin.close();p.wait();print(out,n,n/60)
rim('ciambella-oro-rosa-sul-cono.mp4',[(12,84),(153+9,276),(330+9,531-4),(531+9,531+185),(789+9,995)],'ciambella-ritmo-veloce.mp4',True)
rim('palla-d-oro-sulla-griglia.mp4',[(807+18,1034),(528+9,776),(330+9,524),(150+9,306),(0,112)],'palla-d-oro-al-contrario.mp4',True)

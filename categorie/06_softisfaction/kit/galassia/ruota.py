# il film e' un anello: qui si sceglie da che fotogramma farlo cominciare (e si aggiunge la prima scritta). uso: ruota.py in.mp4 a.wav 662 uscita.mp4
import sys,subprocess,wave;from film import *
src,wav,K0,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
w=wave.open(wav);x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2);x=np.roll(x,-K0*800,axis=0);o=wave.open('ar.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(48000);o.writeframes(x.tobytes());o.close()
T2=layer([(222,92,'Look closer')]);T2=(T2[0],np.clip(cv2.GaussianBlur(T2[0],(0,0),7)*1.5+cv2.GaussianBlur(T2[0],(0,0),26)*1.3,0,1)[...,None]/1.5)
def paint2(o,a,k):   # ombra piu forte: sotto ci sono lustrini chiari
    if k<=0: return o
    m,s=a;z=o[60:400].astype('f4')*(1-.74*np.clip(s[60:400]*1.5,0,1)*k);q=m[60:400]*k;o[60:400]=(z*(1-q)+np.array([255,250,242],'f4')*q).clip(0,255).astype('u1');return o
rd=lambda ss,n:subprocess.Popen(f"ffmpeg -loglevel error -i {src} -vf select='between(n\\,{ss}\\,{ss+n-1})',scale=in_color_matrix=bt709:in_range=tv -fps_mode passthrough -f rawvideo -pix_fmt rgb24 -".split(),stdout=subprocess.PIPE)
p=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 60 -i - -i ar.wav -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset slow -crf 19 -maxrate 30M -bufsize 30M -pix_fmt yuv420p -g 120 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart {out}".split(),stdin=subprocess.PIPE)
j=0
for s,n in((K0,NF-K0),(0,K0)):
    r=rd(s,n)
    for _ in range(n):
        f=np.frombuffer(r.stdout.read(W*H*3),'u1').reshape(H,W,3).copy();t=j/60;f=paint2(f,T2,min(sm((t+.05)/.2),1-sm((t-1.75)/.35)));p.stdin.write(f.tobytes());j+=1
p.stdin.close();assert p.wait()==0;print(j)

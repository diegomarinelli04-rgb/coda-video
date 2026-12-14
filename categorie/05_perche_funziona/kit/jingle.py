import numpy as np, wave
SR=48000; BPM=124; B=60/BPM
NOTE={'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'B4':493.88,'C5':523.25,'D5':587.33,'E5':659.25,'F5':698.46,'G5':783.99,'C3':130.81,'D3':146.83,'F3':174.61,'G3':196.0,'A3':220.0,'C2':65.41,'F2':87.31,'G2':98.0,'D2':73.42}
mel1=[('E5',1),('E5',1),('E5',2),('E5',1),('E5',1),('E5',2),('E5',1),('G5',1),('C5',1.5),('D5',.5),('E5',4),
      ('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('E5',1),('D5',1),('D5',1),('E5',1),('D5',2),('G5',2),
      ('E5',1),('E5',1),('E5',2),('E5',1),('E5',1),('E5',2),('E5',1),('G5',1),('C5',1.5),('D5',.5),('E5',4),
      ('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('G5',1),('G5',1),('F5',1),('D5',1),('C5',4)]
bass=['C3','C3','C3','C3','F3','C3','D3','G3','C3','C3','C3','C3','F3','C3','G3','C3']
TOTAL=40.0
n=int(SR*TOTAL); out=np.zeros(n)
def glock(f,dur,amp):
    L=int(SR*min(dur+1.2,2.0)); t=np.arange(L)/SR
    s=np.sin(2*np.pi*f*t)*np.exp(-t*3.5)+0.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9)+0.15*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*16)
    return s*amp*np.minimum(1,t/0.003)
def pluck(f,dur,amp):
    L=int(SR*dur*0.95); t=np.arange(L)/SR
    s=sum(np.sin(2*np.pi*f*k*t)/k for k in (1,2,3))*np.exp(-t*4)
    return s*amp*np.minimum(1,t/0.01)
rng=np.random.default_rng(1)
def bells(amp):
    L=int(SR*0.12); t=np.arange(L)/SR
    x=rng.standard_normal(L); X=np.fft.rfft(x); f=np.fft.rfftfreq(L,1/SR); X[f<5000]=0
    return np.fft.irfft(X,L)*np.exp(-t*35)*amp
def add(t0,s):
    i=int(t0*SR); j=min(n,i+len(s)); 
    if i<n: out[i:j]+=s[:j-i]
chorus_beats=sum(d for _,d in mel1)  # 64 beats
t0=0.0; rep=0
while t0<TOTAL:
    tt=t0
    for nm,d in mel1:
        f=NOTE[nm]*(2 if rep%2 else 1)*0.5 if False else NOTE[nm]
        add(tt, glock(f, d*B, 0.32))
        tt+=d*B
    for k,bn in enumerate(bass):
        for h in range(2):
            add(t0+(k*4+h*2)*B, pluck(NOTE[bn]/2 if h else NOTE[bn], 2*B, 0.22))
    for k in range(int(chorus_beats*2)):
        add(t0+k*B/2, bells(0.18 if k%2==0 else 0.1))
    t0+=chorus_beats*B; rep+=1
out=out/np.max(np.abs(out))*0.8
st=np.stack([out,out],1)
with wave.open('music/09_jingle_bells_synth.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok', chorus_beats*B)

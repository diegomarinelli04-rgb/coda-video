# Carillon + pizzicato sintetizzati: "Auld Lang Syne" / "Valzer delle candele" (melodia tradizionale scozzese, pubblico dominio).
# Uscita: music/13_auld_lang_syne_musicbox_synth.wav (stereo 48 kHz, ~46 s). Usata nell'ep. 17 (bollicine dello spumante, 30/12).
import numpy as np, wave
SR = 48000; BPM = 108; B = 60/BPM
def hz(m): return 440*2**((m - 69)/12)
M = {'C4':60,'D4':62,'E4':64,'F#4':66,'G4':67,'A4':69,'B4':71,'C5':72,'D5':74,'E5':76,'F#5':78,'G5':79,
     'G2':43,'A2':45,'B2':47,'C3':48,'D3':50,'E3':52,'G3':55}
# strofa (in sol maggiore, 4/4), levare di 1 battito
MEL = [('D4',1),
       ('G4',1.5),('G4',.5),('G4',1),('B4',1), ('A4',1.5),('G4',.5),('A4',1),('B4',1),
       ('G4',1.5),('G4',.5),('B4',1),('D5',1), ('E5',3),('E5',1),
       ('D5',1.5),('B4',.5),('B4',1),('G4',1), ('A4',1.5),('G4',.5),('A4',1),('B4',1),
       ('G4',1.5),('E4',.5),('E4',1),('D4',1), ('G4',3)]
CH = ['G3','D3','G3','C3','G3','D3','C3','G3']   # basso per battuta
TRI = {'G3':['B4','D5'],'D3':['A4','F#5'],'C3':['G4','E5']}
TOTAL = 46.0
n = int(SR*TOTAL); L_ = np.zeros(n); R_ = np.zeros(n)
rng = np.random.default_rng(13)
def box(f, amp):
    L = int(SR*2.0); t = np.arange(L)/SR
    s = (np.sin(2*np.pi*f*t)*np.exp(-t*2.8) + 0.28*np.sin(2*np.pi*f*2*t)*np.exp(-t*5)
         + 0.16*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*8) + 0.08*np.sin(2*np.pi*f*5.43*t)*np.exp(-t*14))
    return s*amp*np.minimum(1, t/0.002)
def pluck(f, amp, dec=9.0):
    """pizzicato: corda pizzicata corta, suona come una bollicina"""
    L = int(SR*0.6); t = np.arange(L)/SR
    s = sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*dec*k**0.7)/k for k in (1, 2, 3, 4))
    return s*amp*np.minimum(1, t/0.003)
def pad(f, dur, amp):
    L = int(SR*dur); t = np.arange(L)/SR
    s = sum(np.sin(2*np.pi*f*k*t)/k**1.5 for k in (1, 2, 3))*np.exp(-t*1.6)
    return s*amp*np.minimum(1, t/0.01)
def bell(amp):
    L = int(SR*0.1); t = np.arange(L)/SR
    x = rng.standard_normal(L); X = np.fft.rfft(x); f = np.fft.rfftfreq(L, 1/SR); X[f < 6000] = 0
    return np.fft.irfft(X, L)*np.exp(-t*45)*amp
def add(t0, s, pan=0.0):
    i = int(t0*SR); j = min(n, i + len(s))
    if i >= n: return
    L_[i:j] += s[:j-i]*(1 - pan)*0.5*2**0.5; R_[i:j] += s[:j-i]*(1 + pan)*0.5*2**0.5
t0 = 0.0; rep = 0
while t0 < TOTAL:
    tt = t0
    for nm, d in MEL:
        f = hz(M[nm] + 12)
        add(tt, box(f, 0.30), pan=-0.15)
        if rep % 2 == 1: add(tt + 0.004, box(f*2, 0.06), pan=0.25)
        tt += d*B
    bar0 = t0 + B
    for k, bn in enumerate(CH):
        b = bar0 + k*4*B
        add(b, pad(hz(M[bn]), 4*B, 0.16), pan=0.1)
        for h in range(4):
            add(b + h*B, pluck(hz(M[bn]) if h % 2 == 0 else hz(M[bn] + 7), 0.16), pan=-0.3)
            for cn in TRI[bn]: add(b + h*B + B/2, pluck(hz(M[cn]), 0.05, 12), pan=0.35)
        for h in range(8): add(b + h*B/2, bell(0.08 if h % 2 == 0 else 0.04), pan=0.4)
    t0 = bar0 + len(CH)*4*B - B  # il levare successivo cade sull'ultimo battito
    rep += 1
st = np.stack([L_, R_], 1)
fo = int(SR*2.0); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = st/np.max(np.abs(st))*0.8
with wave.open('music/13_auld_lang_syne_musicbox_synth.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok')

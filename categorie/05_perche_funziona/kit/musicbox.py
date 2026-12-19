# Carillon natalizio sintetizzato: "We Wish You a Merry Christmas" (tradizionale, pubblico dominio).
# Uscita: music/10_we_wish_musicbox_synth.wav (stereo 48 kHz, ~46 s). Usata nell'ep. 06 (palla di neve).
import numpy as np, wave
SR = 48000; BPM = 150; B = 60/BPM
N = {'C3':130.81,'D3':146.83,'E3':164.81,'F3':174.61,'G3':196.0,'A3':220.0,'B3':246.94,
     'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'B4':493.88,
     'C5':523.25,'D5':587.33,'E5':659.25,'F5':698.46,'G5':783.99,'A5':880.0}
# melodia (nota, battiti) in 3/4, con levare iniziale di 1 battito
A1 = [('G4',1),
      ('C5',1),('C5',.5),('D5',.5),('C5',.5),('B4',.5), ('A4',1),('A4',1),('A4',1),
      ('D5',1),('D5',.5),('E5',.5),('D5',.5),('C5',.5), ('B4',1),('G4',1),('G4',1),
      ('E5',1),('E5',.5),('F5',.5),('E5',.5),('D5',.5), ('C5',1),('A4',1),('G4',.5),('G4',.5),
      ('A4',1),('D5',1),('B4',1), ('C5',2)]
A2 = [('G4',1),
      ('C5',1),('C5',1),('C5',1), ('B4',2),('B4',1), ('C5',1),('B4',1),('A4',1), ('G4',2),('D5',1),
      ('E5',1),('D5',1),('C5',1), ('G5',1),('G4',1),('G4',.5),('G4',.5), ('A4',1),('D5',1),('B4',1), ('C5',2)]
CH1 = [('C3',['E4','G4']),('F3',['A4','C5']),('D3',['F4','A4']),('G3',['B4','D5']),('C3',['E4','G4']),('A3',['C5','E5']),('F3',['A4','C5']),('C3',['E4','G4'])]
CH2 = [('C3',['E4','G4']),('G3',['B4','D5']),('F3',['A4','C5']),('G3',['B4','D5']),('C3',['E4','G4']),('C3',['E4','G4']),('F3',['A4','C5']),('C3',['E4','G4'])]
TOTAL = 46.0
n = int(SR*TOTAL); L_ = np.zeros(n); R_ = np.zeros(n)
rng = np.random.default_rng(6)
def box(f, amp):
    L = int(SR*2.2); t = np.arange(L)/SR
    s = (np.sin(2*np.pi*f*t)*np.exp(-t*2.6) + 0.28*np.sin(2*np.pi*f*2*t)*np.exp(-t*5)
         + 0.18*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*8) + 0.1*np.sin(2*np.pi*f*5.43*t)*np.exp(-t*14))
    return s*amp*np.minimum(1, t/0.002)
def pad(f, dur, amp):
    L = int(SR*dur); t = np.arange(L)/SR
    s = sum(np.sin(2*np.pi*f*k*t)/k**1.5 for k in (1, 2, 3))*np.exp(-t*2.2)
    return s*amp*np.minimum(1, t/0.008)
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
    for mel, ch in ((A1, CH1), (A2, CH2)):
        tt = t0
        for k, (nm, d) in enumerate(mel):
            add(tt, box(N[nm], 0.30), pan=-0.15)
            add(tt + 0.004, box(N[nm]*2, 0.05), pan=0.25)  # scintillio un'ottava sopra
            tt += d*B
        bar0 = t0 + 1*B  # dopo il levare
        for k, (bn, chd) in enumerate(ch):
            b = bar0 + k*3*B
            add(b, pad(N[bn]/2, 3*B, 0.20), pan=0.1)
            for h in (1, 2):
                for cn in chd: add(b + h*B, pad(N[cn]/2, B, 0.07), pan=0.3)
            for h in range(6): add(b + h*B/2, bell(0.10 if h % 2 == 0 else 0.05), pan=0.4)
        t0 = bar0 + len(ch)*3*B - 1*B  # il levare successivo cade sull'ultimo battito
        if t0 >= TOTAL: break
    rep += 1
st = np.stack([L_, R_], 1)
fo = int(SR*2.0); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = st/np.max(np.abs(st))*0.8
with wave.open('music/10_we_wish_musicbox_synth.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok')

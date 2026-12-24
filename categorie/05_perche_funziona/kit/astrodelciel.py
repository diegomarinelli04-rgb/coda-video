# Carillon natalizio sintetizzato: "Astro del ciel" / "Stille Nacht" (Gruber 1818, pubblico dominio), 6/8 un po' mosso.
# Uscita: music/12_astro_del_ciel_musicbox_synth.wav (stereo 48 kHz, ~44 s). Usata nell'ep. 11 (tappo dello spumante).
import numpy as np, wave
SR = 48000; E8 = 0.25          # durata di una croma (semiminima puntata = 80)
N = {'C3':130.81,'D3':146.83,'E3':164.81,'F3':174.61,'G3':196.0,'A3':220.0,'B3':246.94,
     'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'B4':493.88,
     'C5':523.25,'D5':587.33,'E5':659.25,'F5':698.46,'G5':783.99,'A5':880.0}
MEL = [('G4',1.5),('A4',.5),('G4',1),('E4',3), ('G4',1.5),('A4',.5),('G4',1),('E4',3),
       ('D5',2),('D5',1),('B4',3), ('C5',2),('C5',1),('G4',3),
       ('A4',2),('A4',1),('C5',1.5),('B4',.5),('A4',1), ('G4',1.5),('A4',.5),('G4',1),('E4',3),
       ('A4',2),('A4',1),('C5',1.5),('B4',.5),('A4',1), ('G4',1.5),('A4',.5),('G4',1),('E4',3),
       ('D5',2),('D5',1),('F5',1.5),('D5',.5),('B4',1), ('C5',3),('E5',3),
       ('C5',1.5),('G4',.5),('E4',1),('G4',1.5),('F4',.5),('D4',1), ('C4',6)]
CH = [('C3',['E4','G4']),('C3',['E4','G4']),('G3',['B3','D4']),('C3',['E4','G4']),
      ('F3',['A3','C4']),('C3',['E4','G4']),('F3',['A3','C4']),('C3',['E4','G4']),
      ('G3',['B3','F4']),('C3',['E4','G4']),('G3',['B3','F4']),('C3',['E4','G4'])]
TOTAL = 44.0
n = int(SR*TOTAL); L_ = np.zeros(n); R_ = np.zeros(n)
rng = np.random.default_rng(12)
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
t0 = 0.0
while t0 < TOTAL:
    tt = t0
    for nm, d in MEL:
        add(tt, box(N[nm]*2, 0.30), pan=-0.15)            # carillon un'ottava sopra
        add(tt + 0.004, box(N[nm]*4, 0.04), pan=0.25)      # scintillio
        tt += d*E8
    for k, (bn, chd) in enumerate(CH):
        b = t0 + k*6*E8
        add(b, pad(N[bn], 6*E8, 0.22), pan=0.1)
        for h in (2, 4):
            for cn in chd: add(b + h*E8, pad(N[cn], 2*E8, 0.06), pan=0.3)
        for h in range(6): add(b + h*E8, bell(0.10 if h % 3 == 0 else 0.04), pan=0.4)
    t0 += len(CH)*6*E8
st = np.stack([L_, R_], 1)
fo = int(SR*2.0); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = st/np.max(np.abs(st))*0.8
with wave.open('music/12_astro_del_ciel_musicbox_synth.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok')

# "Deck the Halls" (tradizionale, pubblico dominio) in stile pizzicato + celesta, sintetizzata.
# Uscita: music/11_deck_the_halls_pizzicato_synth.wav (stereo 48 kHz, ~44 s). Usata nell'ep. 07 (scotch).
import numpy as np, wave
SR = 48000; BPM = 128; B = 60/BPM
NAMES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def hz(nm):
    o = int(nm[-1]); k = NAMES.index(nm[:-1])
    return 440.0*2**((k - 9)/12 + (o - 4))
# 16 battute in 4/4 (nota, battiti)
L1 = [('G5',1.5),('F5',.5),('E5',1),('D5',1), ('C5',1),('D5',1),('E5',1),('C5',1),
      ('D5',.5),('E5',.5),('F5',.5),('D5',.5),('E5',1.5),('D5',.5), ('C5',1),('B4',1),('C5',2)]
L3 = [('D5',1.5),('E5',.5),('F5',1),('D5',1), ('E5',1.5),('F5',.5),('G5',1),('D5',1),
      ('E5',.5),('F#5',.5),('G5',1),('A5',.5),('B5',.5),('C6',1), ('B5',1),('A5',1),('G5',2)]
L4 = [('G5',1.5),('F5',.5),('E5',1),('D5',1), ('C5',1),('D5',1),('E5',1),('C5',1),
      ('A5',.5),('A5',.5),('A5',.5),('A5',.5),('G5',1.5),('F5',.5), ('E5',1),('D5',1),('C5',2)]
MEL = L1 + L1 + L3 + L4
CH = ['C','C','G','C', 'C','C','G','C', 'G','G','D','G', 'C','C','F','C']
CHORD = {'C':['C3','E3','G3'], 'G':['G2','B2','D3'], 'D':['D3','F#3','A3'], 'F':['F2','A2','C3']}
TOTAL = 44.0
n = int(SR*TOTAL); L_ = np.zeros(n); R_ = np.zeros(n)
rng = np.random.default_rng(7)
def pizz(f, amp, dur=0.9):
    L = int(SR*dur); t = np.arange(L)/SR
    s = sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5 + 3*k))/k**0.9 for k in range(1, 7))
    nz = rng.standard_normal(L)*np.exp(-t*260)*0.15
    return (s + nz)*amp*np.minimum(1, t/0.0015)
def celesta(f, amp):
    L = int(SR*1.6); t = np.arange(L)/SR
    s = np.sin(2*np.pi*f*t)*np.exp(-t*3) + 0.3*np.sin(2*np.pi*f*4.02*t)*np.exp(-t*9)
    return s*amp*np.minimum(1, t/0.002)
def shaker(amp):
    L = int(SR*0.07); t = np.arange(L)/SR
    x = rng.standard_normal(L); X = np.fft.rfft(x); f = np.fft.rfftfreq(L, 1/SR); X[f < 5500] = 0
    return np.fft.irfft(X, L)*np.exp(-t*60)*amp
def add(t0, s, pan=0.0):
    i = int(t0*SR); j = min(n, i + len(s))
    if i >= n: return
    L_[i:j] += s[:j-i]*(1 - pan)*0.5*2**0.5; R_[i:j] += s[:j-i]*(1 + pan)*0.5*2**0.5
t0 = 0.0; rep = 0
while t0 < TOTAL:
    tt = t0
    for nm, d in MEL:
        f = hz(nm)
        add(tt, pizz(f, 0.30), pan=-0.2)
        if rep % 2 == 1 or d >= 1: add(tt + 0.003, celesta(f*2, 0.07), pan=0.3)
        tt += d*B
    for k, cn in enumerate(CH):
        b = t0 + k*4*B; ch = CHORD[cn]
        add(b, pizz(hz(ch[0])/2, 0.30, 1.2), pan=0.05)
        add(b + 2*B, pizz(hz(ch[0])/2*1.5, 0.20, 1.0), pan=0.05)
        for h in (1, 3):
            for nm in ch: add(b + h*B, pizz(hz(nm), 0.07, 0.5), pan=0.35)
        for h in range(8): add(b + h*B/2, shaker(0.09 if h % 2 else 0.05), pan=0.45)
    t0 += len(CH)*4*B; rep += 1
st = np.stack([L_, R_], 1)
fo = int(SR*2.0); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = st/np.max(np.abs(st))*0.8
with wave.open('music/11_deck_the_halls_pizzicato_synth.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok', len(CH)*4*B)

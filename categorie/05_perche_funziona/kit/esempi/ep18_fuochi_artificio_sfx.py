import numpy as np, wave
SR = 48000; DUR = 40.0; OUTRO = 36.7
rng = np.random.default_rng(18)
out = np.zeros(int(SR*DUR))

def band_noise(n, lo, hi):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1/SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y/np.max(np.abs(y))
def add(t, sig, gain):
    i = int(max(0, t)*SR); j = min(len(out), i + len(sig))
    if j > i: out[i:j] += sig[:j-i]*gain
def env(n, a, d):
    t = np.arange(n)/SR
    return np.minimum(1, t/max(a, 1e-4))*np.exp(-np.maximum(0, t - a)/d)
def whoosh(dur=0.45):
    n = int(SR*dur); x = band_noise(n, 300, 5000); t = np.linspace(0, 1, n)
    return x*np.sin(np.pi*t)**2
def blip(f0=900, f1=1500, dur=0.12):
    n = int(SR*dur); f = np.linspace(f0, f1, n); ph = 2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(n, 0.004, 0.04)
def pop():
    n = int(SR*0.12); t = np.arange(n)/SR
    f = 600*np.exp(-t*30) + 250; ph = 2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(n, 0.002, 0.03)
def ding():
    n = int(SR*1.0); t = np.arange(n)/SR
    s = sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, a, k in ((1046, 1, 4), (1568, .6, 5), (2093, .35, 7)))
    s2 = np.zeros(n); d = int(0.09*SR)
    s2[d:] = sum(a*np.sin(2*np.pi*f*t[:n-d])*np.exp(-t[:n-d]*k) for f, a, k in ((1568, 1, 4), (2349, .5, 6)))
    return (s + s2)*0.5
def buzz():
    n = int(SR*0.3); t = np.arange(n)/SR
    return np.sign(np.sin(2*np.pi*140*t))*0.5*env(n, 0.005, 0.12)
def click():
    n = int(SR*0.25); t = np.arange(n)/SR
    return band_noise(n, 1500, 9000)*env(n, 0.001, 0.008) + 0.5*np.sin(2*np.pi*3200*t)*np.exp(-t*30)
def boom(big=False):
    n = int(SR*(2.2 if big else 1.5)); t = np.arange(n)/SR
    f = 75 + 60*np.exp(-t*12); ph = 2*np.pi*np.cumsum(f)/SR
    thump = np.sin(ph)*env(n, 0.004, 0.35 if big else 0.22)
    body = band_noise(n, 60, 900)*env(n, 0.002, 0.25 if big else 0.14)
    snap = band_noise(n, 1500, 9000)*env(n, 0.0005, 0.02)
    return thump*0.9 + body*0.6 + snap*0.4
def crackle(dur=1.4, dens=70):
    n = int(SR*dur); s = np.zeros(n)
    for _ in range(int(dur*dens)):
        i = rng.integers(int(0.15*SR), n - 600); L = rng.integers(80, 500)
        tt = i/n
        s[i:i+L] += rng.standard_normal(L)*np.exp(-np.arange(L)/rng.uniform(20, 70))*rng.uniform(.3, 1)*(1 - tt)
    X = np.fft.rfft(s); f = np.fft.rfftfreq(n, 1/SR); X[f < 1800] = 0
    s = np.fft.irfft(X, n); return s/(np.max(np.abs(s)) + 1e-9)
def whistle(dur=0.55):
    n = int(SR*dur); t = np.arange(n)/SR
    f = np.linspace(900, 2600, n); ph = 2*np.pi*np.cumsum(f)/SR
    e = np.minimum(1, t/0.05)*np.minimum(1, (dur - t)/0.04)
    return (np.sin(ph)*0.6 + band_noise(n, 2000, 7000)*0.3)*e
def sizzle(dur):
    n = int(SR*dur); t = np.arange(n)/SR
    return band_noise(n, 3000, 12000)*(0.6 + 0.4*np.sin(2*np.pi*13*t))*np.minimum(1, t/0.05)*np.minimum(1, (dur - t)/0.05)
def roar(dur):
    n = int(SR*dur); t = np.arange(n)/SR
    return band_noise(n, 80, 700)*(0.7 + 0.3*np.sin(2*np.pi*3.1*t))*np.minimum(1, t/0.3)*np.minimum(1, (dur - t)/0.4)
def sweep(f0, f1, dur):
    n = int(SR*dur); t = np.arange(n)/SR
    f = np.geomspace(f0, f1, n); ph = 2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph) + 0.3*np.sin(2*ph))*np.sin(np.pi*t/dur)**0.6
def chime():
    n = int(SR*1.2); t = np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, a, k in ((1318, 1, 3), (1975, .5, 4), (2637, .3, 6)))*0.5
def shimmer():
    n = int(SR*1.4); s = np.zeros(n)
    for i, f in enumerate((1568, 1760, 2093, 2349, 2637, 3136)):
        d = int(i*0.07*SR); t = np.arange(n - d)/SR
        s[d:] += np.sin(2*np.pi*f*t)*np.exp(-t*4)
    return s/6

def firework(t0, g=1.0, roc=True, big=False):
    if roc: add(t0 - 0.55, whistle(0.55), 0.06*g)
    add(t0, boom(big), 0.22*g); add(t0 + 0.05, crackle(1.6 if not big else 2.2), 0.07*g)

# --- intro: cielo di fuochi
for t0 in (0.0, 0.15, 1.55, 2.5, 3.3, 4.2, 5.1, 5.9, 6.8, 7.6):
    firework(t0, 1.0 if t0 < 2 else 0.6, roc=t0 > 0.1)
add(2.0, whoosh(0.4), 0.15); add(2.24, pop(), 0.25); add(3.44, pop(), 0.25)
for i in range(6): add(4.6 + i*0.28, blip(500, 700, 0.06), 0.08)
add(7.52, ding(), 0.28); add(7.55, buzz(), 0.08)
# --- il guscio
add(8.6, whoosh(0.6), 0.22); add(8.95, sweep(300, 1400, 0.8), 0.06); add(9.75, pop(), 0.2)
add(9.95, pop(), 0.18); add(11.42, pop(), 0.2)
for i in range(14): add(11.45 + i*0.03, blip(1200 + 40*i, 1700 + 40*i, 0.05), 0.05)
for i in range(14): add(12.55 + i*0.06, blip(900, 1300, 0.05), 0.06)
add(13.75, sizzle(0.8), 0.12)
add(14.52, boom(True), 0.5); add(14.55, crackle(2.4, 110), 0.12)
# --- l'atomo
add(15.3, whoosh(0.5), 0.2); add(15.35, roar(3.9), 0.12)
add(16.0, sweep(400, 1200, 0.25), 0.1); add(16.6, pop(), 0.18)
add(18.06, sweep(300, 1600, 0.55), 0.12)
add(19.38, sweep(1600, 400, 0.55), 0.1); add(19.95, chime(), 0.2)
add(20.6, sweep(300, 1600, 0.35), 0.09); add(21.45, sweep(1600, 400, 0.4), 0.08); add(21.85, chime(), 0.18)
add(22.16, shimmer(), 0.22)
# --- ogni metallo il suo colore
add(22.85, whoosh(0.5), 0.2)
for i in range(4): add(23.05 + i*0.1, pop(), 0.14)
for t0 in (24.88, 25.96, 27.04, 28.08):
    firework(t0, 0.75)
    for rep in (1, 2): firework(t0 + rep*1.35, 0.35, roc=False)
    add(t0 + 0.12, blip(800, 1400), 0.18)
# --- il blu
add(28.95, whoosh(0.5), 0.18)
for k, t0 in enumerate((29.05, 30.1, 31.15, 32.2)): firework(t0, 0.55, roc=False)
add(30.65, sweep(250, 900, 1.05), 0.08)
for i in range(3): add(31.6 + i*0.16, blip(1500, 1500, 0.08), 0.12)
add(32.2, pop(), 0.2); add(32.25, shimmer(), 0.16)
# --- finale
for t0 in (33.35, 33.6, 33.95, 34.3, 34.65, 35.0, 35.35, 35.7, 36.05):
    firework(t0, 0.55)
add(33.55, pop(), 0.16); add(34.14, pop(), 0.2); add(34.32, pop(), 0.2)
add(OUTRO + 1.22, click(), 0.25)
pk = np.max(np.abs(out)); out = out/pk*0.9 if pk > 0.9 else out
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok', pk)

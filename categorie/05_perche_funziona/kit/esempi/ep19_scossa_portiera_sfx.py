import numpy as np, wave
SR = 48000; DUR = 42.6; OUTRO = 39.28
rng = np.random.default_rng(19)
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
def zap(big=False):
    """scossa: schiocco secco + crepitio elettrico + ronzio breve"""
    dur = 0.7 if big else 0.5; n = int(SR*dur); t = np.arange(n)/SR
    snap = band_noise(n, 2000, 14000)*env(n, 0.0005, 0.012)
    crack = np.zeros(n)
    for _ in range(40 if big else 25):
        i = rng.integers(0, int(n*0.6)); L = rng.integers(60, 400)
        crack[i:i+L] += rng.standard_normal(min(L, n - i))*np.exp(-np.arange(min(L, n - i))/rng.uniform(15, 60))
    crack = crack/(np.max(np.abs(crack)) + 1e-9)*env(n, 0.001, 0.12)
    hum = np.sign(np.sin(2*np.pi*95*t))*0.4*env(n, 0.002, 0.08)
    zz = np.sin(2*np.pi*(1800 + 900*np.sin(2*np.pi*60*t))*t)*env(n, 0.001, 0.05)
    return snap*0.9 + crack*0.6 + hum*0.5 + zz*0.3
def rub(dur):
    """vestiti che strisciano sul sedile"""
    n = int(SR*dur); t = np.arange(n)/SR
    x = band_noise(n, 900, 6000)*(0.55 + 0.45*np.abs(np.sin(2*np.pi*3.2*t)))
    return x*np.minimum(1, t/0.15)*np.minimum(1, (dur - t)/0.2)
def hum(dur, f0=110, f1=220):
    n = int(SR*dur); t = np.arange(n)/SR
    f = np.linspace(f0, f1, n); ph = 2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph) + 0.4*np.sin(3*ph) + 0.15*band_noise(n, 2000, 8000))*np.minimum(1, t/0.3)*np.minimum(1, (dur - t)/0.2)
def thud():
    n = int(SR*0.25); t = np.arange(n)/SR
    f = 160*np.exp(-t*20) + 60; ph = 2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(n, 0.002, 0.06)

# --- aggancio: la mano e la scossa
add(0.25, whoosh(0.6), 0.12)
add(2.39, zap(True), 0.55)
add(3.14, pop(), 0.15)
add(4.04, whoosh(0.4), 0.14); add(5.35, pop(), 0.25); add(6.43, pop(), 0.25)
for i in range(6): add(7.25 + i*0.27, blip(500, 700, 0.06), 0.08)
add(9.87, ding(), 0.28); add(9.9, buzz(), 0.08)
# --- sul sedile
add(10.77, whoosh(0.55), 0.2)
add(11.0, rub(2.5), 0.11)
for i in range(16): add(12.3 + i*0.16, blip(700 + 30*i, 1300 + 30*i, 0.07), 0.05)
add(14.8, hum(1.4, 110, 180), 0.06)
add(16.2, sweep(300, 1800, 1.0), 0.09)
for i in range(8): add(16.2 + i*0.12, click(), 0.05)
# --- suole di gomma e aria secca
add(17.75, whoosh(0.5), 0.2)
for k in range(4): add(18.3 + k*0.22 + 0.6, thud(), 0.22)
add(19.9, sweep(1400, 300, 1.3), 0.07)
add(21.6, hum(1.9, 150, 150), 0.05)
for i in range(10): add(21.65 + i*0.18, zap()[:int(SR*0.06)], 0.05)
# --- il dito si avvicina: ZAC
add(23.55, whoosh(0.5), 0.18)
add(24.0, hum(1.6, 120, 320), 0.08)
add(24.9, pop(), 0.14)
add(25.645, zap(True), 0.6)
add(27.25, pop(), 0.22); add(28.1, ding(), 0.22)
# --- il trucco
add(29.05, whoosh(0.5), 0.18); add(29.1, chime(), 0.16)
add(30.9, click(), 0.18)
for i in range(16): add(31.35 + i*0.22, blip(1100, 600, 0.09), 0.045)
add(33.1, sweep(1200, 200, 1.9), 0.05)
add(35.0, shimmer(), 0.22); add(35.05, chime(), 0.14)
add(36.77, pop(), 0.2); add(36.95, pop(), 0.2)
add(OUTRO + 1.22, click(), 0.25)
pk = np.max(np.abs(out)); out = out/pk*0.9 if pk > 0.9 else out
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok', pk)

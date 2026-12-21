import numpy as np, wave
SR = 48000; DUR = 36.6
rng = np.random.default_rng(7)
out = np.zeros(int(SR*DUR))

def band_noise(n, lo, hi):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1/SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y/np.max(np.abs(y))

def add(t, sig, gain):
    i = int(t*SR); j = min(len(out), i + len(sig))
    out[i:j] += sig[:j-i]*gain

def env(n, a, d):
    t = np.arange(n)/SR
    e = np.minimum(1, t/max(a, 1e-4))*np.exp(-np.maximum(0, t - a)/d); return e

def whoosh(dur=0.45):
    n = int(SR*dur); x = band_noise(n, 300, 5000); t = np.linspace(0, 1, n)
    return x*np.sin(np.pi*t)**2

def blip(f0=900, f1=1500, dur=0.12):
    n = int(SR*dur); t = np.arange(n)/SR
    f = np.linspace(f0, f1, n); ph = 2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(n, 0.004, 0.04)

def ding():
    n = int(SR*1.0); t = np.arange(n)/SR
    s = sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, a, k in ((1046, 1, 4), (1568, .6, 5), (2093, .35, 7)))
    s2 = np.zeros(n); d = int(0.09*SR)
    s2[d:] = sum(a*np.sin(2*np.pi*f*t[:n-d])*np.exp(-t[:n-d]*k) for f, a, k in ((1568, 1, 4), (2349, .5, 6)))
    return (s + s2)*0.5

def click():
    n = int(SR*0.25); t = np.arange(n)/SR
    return band_noise(n, 1500, 9000)*env(n, 0.001, 0.008) + 0.5*np.sin(2*np.pi*3200*t)*np.exp(-t*30)

def crack():
    n = int(SR*0.5); t = np.arange(n)/SR
    return band_noise(n, 800, 12000)*env(n, 0.0005, 0.02) + 0.6*np.sin(2*np.pi*2600*t)*np.exp(-t*18) + 0.5*np.sin(2*np.pi*140*t)*np.exp(-t*25)

def hiss(dur=2.6):
    n = int(SR*dur); t = np.arange(n)/SR
    e = np.minimum(1, t/0.04)*np.exp(-t/0.9)
    return band_noise(n, 3000, 14000)*e

def fizz(dur):
    n = int(SR*dur); s = np.zeros(n)
    for _ in range(int(dur*55)):
        i = rng.integers(0, n - 400); L = rng.integers(60, 300)
        s[i:i+L] += rng.standard_normal(L)*np.exp(-np.arange(L)/30)*rng.uniform(.2, 1)
    X = np.fft.rfft(s); f = np.fft.rfftfreq(n, 1/SR); X[f < 2500] = 0
    s = np.fft.irfft(X, n); return s/np.max(np.abs(s))

def clunk():
    n = int(SR*0.6); t = np.arange(n)/SR
    return 0.9*np.sin(2*np.pi*95*t)*np.exp(-t*14) + 0.4*np.sin(2*np.pi*1900*t)*np.exp(-t*20) + band_noise(n, 200, 3000)*env(n, .001, .03)*0.5

def pop():
    return blip(600, 1100, 0.07)


def tick():
    n=int(SR*0.06); t=np.arange(n)/SR
    return band_noise(n,2000,8000)*np.exp(-t*120)
def squish(dur=1.5, f0=320, f1=90):
    n=int(SR*dur); t=np.arange(n)/SR
    f=np.geomspace(f0,f1,n); ph=2*np.pi*np.cumsum(f)/SR
    wob=1+0.25*np.sin(2*np.pi*7*t)
    return np.sin(ph*wob)*np.minimum(1,t/0.03)*np.exp(-t/ (dur*0.7))
def knife():
    n=int(SR*0.35); t=np.linspace(0,1,n)
    return band_noise(n,2500,12000)*np.sin(np.pi*t)**3
def chime():
    n=int(SR*1.2); t=np.arange(n)/SR
    return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k)*a for f,a,k in ((1318,1,3),(1760,.7,4),(2637,.5,5),(3520,.3,6)))*0.4
def buzz():
    n=int(SR*0.25); t=np.arange(n)/SR
    return np.sign(np.sin(2*np.pi*140*t))*np.exp(-t*10)*0.4
def tick():
    n=int(SR*0.06); t=np.arange(n)/SR
    return band_noise(n,2000,8000)*np.exp(-t*120)
def squish(dur=1.5, f0=320, f1=90):
    n=int(SR*dur); t=np.arange(n)/SR
    f=np.geomspace(f0,f1,n); ph=2*np.pi*np.cumsum(f)/SR
    wob=1+0.25*np.sin(2*np.pi*7*t)
    return np.sin(ph*wob)*np.minimum(1,t/0.03)*np.exp(-t/ (dur*0.7))
def knife():
    n=int(SR*0.35); t=np.linspace(0,1,n)
    return band_noise(n,2500,12000)*np.sin(np.pi*t)**3
def chime():
    n=int(SR*1.2); t=np.arange(n)/SR
    return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k)*a for f,a,k in ((1318,1,3),(1760,.7,4),(2637,.5,5),(3520,.3,6)))*0.4
def buzz():
    n=int(SR*0.25); t=np.arange(n)/SR
    return np.sign(np.sin(2*np.pi*140*t))*np.exp(-t*10)*0.4

def water(dur, lo, hi, att=0.1, rel=0.3):
    n=int(SR*dur); t=np.arange(n)/SR
    e=np.minimum(1,t/att)*np.minimum(1,(dur-t)/rel)
    x=band_noise(n,lo,hi); mod=1+0.3*np.sin(2*np.pi*3*t+np.sin(2*np.pi*0.7*t))
    return x*e*mod
def crackle(dur):
    return fizz(dur)
def hum(dur):
    n=int(SR*dur); t=np.arange(n)/SR
    return (np.sin(2*np.pi*100*t)+0.5*np.sin(2*np.pi*200*t))*np.minimum(1,t/0.1)*np.minimum(1,(dur-t)/0.1)
def powerdown():
    n=int(SR*0.6); t=np.arange(n)/SR; f=np.geomspace(500,70,n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4)
def powerup():
    n=int(SR*0.5); t=np.arange(n)/SR; f=np.geomspace(200,900,n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,t/0.05)*np.exp(-t*4)
def shimmer():
    n=int(SR*1.1); t=np.arange(n)/SR; s=np.zeros(n)
    for k,f in enumerate((1568,2093,2637,3136,4186)):
        d=int(k*0.07*SR); s[d:]+=np.sin(2*np.pi*f*t[:n-d])*np.exp(-t[:n-d]*5)*(1-k*0.12)
    return s*0.35
def suck(dur=1.4):
    n=int(SR*dur); t=np.arange(n)/SR; x=band_noise(n,400,6000)
    e=np.minimum(1,t/0.15)*np.minimum(1,(dur-t)/0.35)
    return x*e*(0.6+0.4*np.sin(2*np.pi*t/dur*0.5))
def wobble(dur=1.8):
    n=int(SR*dur); t=np.arange(n)/SR; f=700+120*np.sin(2*np.pi*7*t)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,t/0.1)*np.minimum(1,(dur-t)/0.3)*0.5

def pour(dur=0.9):
    return water(dur, 500, 5000, 0.05, 0.25)
def rip(dur=1.1):
    """scotch che si srotola: stick-slip, tanti piccoli scatti"""
    n = int(SR*dur); s = np.zeros(n); t = 0.0
    while t < dur - 0.01:
        i = int(t*SR); L = 260
        s[i:i+L] += rng.standard_normal(min(L, n - i))*np.exp(-np.arange(min(L, n - i))/40)*rng.uniform(.5, 1)
        t += rng.uniform(0.006, 0.016)
    X = np.fft.rfft(s); f = np.fft.rfftfreq(n, 1/SR); X[f < 700] = 0; X[f > 9000] *= 0.4
    s = np.fft.irfft(X, n); s /= np.max(np.abs(s))
    tt = np.arange(n)/SR; return s*np.minimum(1, tt/0.03)*np.minimum(1, (dur - tt)/0.08)
def thump():
    n = int(SR*0.4); t = np.arange(n)/SR
    return np.sin(2*np.pi*np.geomspace(140, 60, n).cumsum()/SR)*np.exp(-t*14) + band_noise(n, 100, 1500)*env(n, .001, .02)*0.4
def zap(dur=1.5):
    n = int(SR*dur); t = np.arange(n)/SR
    z = np.sign(np.sin(2*np.pi*(90 + 30*np.sin(2*np.pi*13*t))*t))*0.25*(0.5 + 0.5*np.abs(np.sin(2*np.pi*5.7*t)))
    return (fizz(dur)*0.8 + z)*np.minimum(1, t/0.02)*np.minimum(1, (dur - t)/0.3)
def sweep(dur=1.3):
    n = int(SR*dur); t = np.arange(n)/SR; f = np.geomspace(300, 1500, n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/dur)*0.4

def zip_tape(dur=0.9, f0=1200, f1=3200):
    """nastro d'acciaio che scorre: fruscio metallico con piccoli scatti"""
    n = int(SR*dur); t = np.arange(n)/SR; x = band_noise(n, 1500, 9000)
    f = np.linspace(60, 110, n); mod = 0.55 + 0.45*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))
    ring = 0.18*np.sin(2*np.pi*np.cumsum(np.linspace(f0, f1, n))/SR)
    return (x*mod + ring)*np.minimum(1, t/0.05)*np.minimum(1, (dur - t)/0.12)
def clack(p=1.0):
    """gancio che batte: ticchettio metallico"""
    n = int(SR*0.12); t = np.arange(n)/SR
    return (np.sin(2*np.pi*2350*p*t)*np.exp(-t*70) + .6*np.sin(2*np.pi*3910*p*t)*np.exp(-t*95) + band_noise(n, 1800, 9000)*np.exp(-t*220))*0.6
def scratch(dur=1.55):
    """matita sul legno"""
    n = int(SR*dur); t = np.arange(n)/SR
    return band_noise(n, 1200, 5200)*(0.55 + 0.45*np.abs(np.sin(2*np.pi*3.3*t + 1.5*np.sin(5*t))))*np.sin(np.pi*np.clip(t/dur, 0, 1))**0.5
add(0.15, zip_tape(0.9), 0.20); add(1.03, clack(0.9), 0.35)
q = 1.45
while q < 3.5: add(q, clack(rng.uniform(.92, 1.08)), 0.30 if q < 2 or q > 2.6 else 0.36); q += 0.147
while q < 6.1: add(q, clack(rng.uniform(.92, 1.08)), 0.10); q += 0.147
add(2.45, whoosh(0.5), 0.25); add(3.62, blip(700, 1200), 0.3); add(4.68, blip(700, 1300), 0.3)
add(6.0, ding(), 0.34)
for tt in (0.1, 7.25, 8.48, 9.3, 13.0, 13.5, 15.35, 17.0, 18.0, 18.72, 20.05, 21.75, 23.95, 24.95, 26.6, 27.9, 30.62, 30.8): add(tt, pop(), 0.16)
for tt in (6.85, 12.3, 17.75, 24.7, 27.35): add(tt, whoosh(0.5), 0.24)
for tt in (7.75, 8.13, 8.52): add(tt, clack(0.8), 0.38)
add(10.05, whoosh(0.6), 0.18); add(10.75, thump(), 0.3); add(10.78, shimmer(), 0.22); add(11.38, pop(), 0.2)
add(13.3, thump(), 0.30); add(14.35, zip_tape(1.0, 900, 1500), 0.11); add(15.35, clack(0.8), 0.42); add(15.5, ding(), 0.26)
add(18.6, thump(), 0.32); add(19.0, zip_tape(1.2, 1500, 900), 0.11); add(20.2, clack(0.75), 0.42); add(20.35, ding(), 0.26)
add(22.55, pop(), 0.22); add(22.8, pop(), 0.22); add(23.97, ding(), 0.22); add(24.12, chime(), 0.14)
add(25.15, shimmer(), 0.20); add(26.98, clunk(), 0.30)
add(27.75, scratch(1.6), 0.20); add(29.4, chime(), 0.24); add(30.05, blip(400, 1300, 0.25), 0.2)
pk=np.max(np.abs(out)); out=out/pk*0.9 if pk>0.9 else out
with wave.open('sfx.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok')

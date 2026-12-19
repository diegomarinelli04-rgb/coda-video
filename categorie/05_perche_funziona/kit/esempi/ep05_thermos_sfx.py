import numpy as np, wave
SR = 48000; DUR = 34.4
rng = np.random.default_rng(3)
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
add(0.0, whoosh(0.5), 0.25); add(0.3, fizz(1.4), 0.12); add(1.95, chime(), 0.18)
add(3.3, blip(500,900,0.1), 0.25); add(5.4, blip(700,1200), 0.3); add(6.72, buzz(), 0.18); add(7.28, ding(), 0.3)
for tt in (0.25,1.95,8.8,9.84,10.64,11.5,13.56,16.96,18.88,20.0,23.6,24.54,25.52,28.6,28.75): add(tt, pop(), 0.16)
add(8.4, whoosh(0.6), 0.28); add(11.6, suck(1.45), 0.2); add(13.0, clunk(), 0.25)
for k in range(10): add(13.7+k*0.33, tick(), 0.12)
add(16.96, wobble(1.8), 0.12); add(20.0, shimmer(), 0.35)
for k in range(5): add(20.7+k*0.38, blip(1400,900,0.09), 0.1)
add(22.4, whoosh(0.5), 0.25); add(25.52, ding(), 0.25); add(28.1, whoosh(0.5), 0.22); add(28.3, chime(), 0.2)
pk=np.max(np.abs(out)); out=out/pk*0.9 if pk>0.9 else out
with wave.open('sfx.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok')

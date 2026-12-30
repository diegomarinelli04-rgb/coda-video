import numpy as np, wave
SR = 48000; DUR = 41.6
rng = np.random.default_rng(17)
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
def rotor(dur):
    """elicottero: colpi di pala ~14 Hz"""
    n = int(SR*dur); t = np.arange(n)/SR; x = band_noise(n, 60, 900)
    chop = np.maximum(0, np.sin(2*np.pi*14*t))**6
    return x*(0.25 + chop)*np.minimum(1, t/0.6)*np.minimum(1, (dur - t)/0.5)
def hydraulic(dur):
    """pistone idraulico: ronzio che sale + sibilo"""
    n = int(SR*dur); t = np.arange(n)/SR; f = np.linspace(110, 170, n); ph = 2*np.pi*np.cumsum(f)/SR
    tone = np.sin(ph) + 0.5*np.sin(2*ph) + 0.25*np.sign(np.sin(3*ph))
    return (0.6*tone + 0.35*band_noise(n, 2500, 9000))*np.minimum(1, t/0.15)*np.minimum(1, (dur - t)/0.2)
def winch(dur):
    """argano: motore che gira con ticchettio"""
    n = int(SR*dur); t = np.arange(n)/SR; ph = 2*np.pi*np.cumsum(np.full(n, 190.0))/SR
    rat = np.maximum(0, np.sin(2*np.pi*22*t))**12
    return (0.5*np.sin(ph)*(1 + 0.3*np.sin(2*np.pi*6*t)) + 0.6*rat*band_noise(n, 1500, 7000))*np.minimum(1, t/0.08)*np.minimum(1, (dur - t)/0.12)
def doors(dur=0.35):
    n = int(SR*dur); t = np.linspace(0, 1, n); return band_noise(n, 200, 2500)*np.sin(np.pi*t)**2
def dingdong():
    n = int(SR*1.4); t = np.arange(n)/SR; s = np.zeros(n)
    for d, f in ((0, 784), (0.32, 622)):
        i = int(d*SR); tt = t[:n - i]; s[i:] += (np.sin(2*np.pi*f*tt) + 0.4*np.sin(2*np.pi*2*f*tt))*np.exp(-tt*3.2)
    return s*0.5
def descend(dur):
    n = int(SR*dur); t = np.arange(n)/SR; f = np.geomspace(240, 120, n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*0.6*np.minimum(1, t/0.2)*np.minimum(1, (dur - t)/0.3) + 0.2*band_noise(n, 100, 800)*np.minimum(1, t/0.2)*np.minimum(1, (dur - t)/0.3)


def wind(dur):
    n = int(SR*dur); t = np.arange(n)/SR; x = band_noise(n, 150, 1400)
    return x*(0.6 + 0.4*np.sin(2*np.pi*0.35*t + 1))*np.minimum(1, t/0.8)*np.minimum(1, (dur - t)/0.8)
def bloop():
    n = int(SR*0.12); t = np.arange(n)/SR; f = np.geomspace(1300, 500, n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n, 0.003, 0.035)
def tink(p=1.0):
    n = int(SR*0.5); t = np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*p*t)*np.exp(-t*k) for f, a, k in ((2637, 1, 9), (3951, .5, 12), (5274, .25, 16)))*0.5 + 0.3*clunk()[:n]
def creak(dur=0.9):
    n = int(SR*dur); t = np.arange(n)/SR; f = 90 + 25*np.sin(2*np.pi*1.3*t)
    saw = 2*((np.cumsum(f)/SR) % 1) - 1
    return saw*0.35*np.minimum(1, t/0.1)*np.minimum(1, (dur - t)/0.25)*(0.6 + 0.4*np.abs(np.sin(2*np.pi*9*t)))
def rumble(dur):
    n = int(SR*dur); t = np.arange(n)/SR
    return (band_noise(n, 40, 260) + 0.4*np.sin(2*np.pi*55*t))*np.minimum(1, t/0.2)*np.minimum(1, (dur - t)/0.3)

def cork_pop():
    n = int(SR*0.5); t = np.arange(n)/SR
    f = 900*np.exp(-t*30) + 180
    body = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*22)
    return 0.9*body + 0.8*band_noise(n, 300, 6000)*env(n, 0.0005, 0.012)
def squeak(dur=1.1):
    n = int(SR*dur); t = np.arange(n)/SR
    f = 700 + 250*np.sin(2*np.pi*7*t) + 300*t
    s = np.sin(2*np.pi*np.cumsum(f)/SR)*(0.5 + 0.5*np.abs(np.sin(2*np.pi*11*t)))
    return s*np.minimum(1, t/0.05)*np.minimum(1, (dur - t)/0.15)*0.6 + band_noise(n, 1500, 5000)*0.15

def sweep_down(dur=0.8):
    n = int(SR*dur); t = np.arange(n)/SR; f = np.geomspace(1400, 300, n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/dur)*0.4
def glass_shards():
    s = np.zeros(int(SR*0.9))
    for k in range(7):
        d = int(rng.uniform(0.02, 0.6)*SR); x = tink(rng.uniform(0.8, 1.4))
        L = min(len(x), len(s) - d); s[d:d+L] += x[:L]*rng.uniform(0.3, 0.7)
    return s

def crinkle(dur):
    """carta stagnola che si accartoccia: crepitii secchi"""
    n = int(SR*dur); s = np.zeros(n)
    for _ in range(int(dur*90)):
        i = rng.integers(0, n - 600); L = rng.integers(80, 500)
        s[i:i+L] += rng.standard_normal(L)*np.exp(-np.arange(L)/rng.uniform(15, 60))*rng.uniform(.2, 1)
    X = np.fft.rfft(s); f = np.fft.rfftfreq(n, 1/SR); X[f < 1200] = 0
    s = np.fft.irfft(X, n); s /= np.max(np.abs(s)); t = np.arange(n)/SR
    return s*np.minimum(1, t/0.03)*np.minimum(1, (dur - t)/0.1)
def tear(dur=0.5):
    return rip(dur)*0.8 + crinkle(dur)*0.5
def mill_hum(dur):
    n = int(SR*dur); t = np.arange(n)/SR; ph = 2*np.pi*np.cumsum(np.full(n, 70.0))/SR
    return (0.6*np.sin(ph) + 0.3*np.sin(2*ph) + 0.25*band_noise(n, 80, 600))*np.minimum(1, t/0.3)*np.minimum(1, (dur - t)/0.4)


def road(dur):
    """rumore di strada nell'abitacolo: rombo basso + fruscio"""
    n = int(SR*dur); t = np.arange(n)/SR
    return (band_noise(n, 40, 220)*0.8 + band_noise(n, 300, 1400)*0.25)*np.minimum(1, t/0.4)*np.minimum(1, (dur - t)/0.5)
def car_pass(dur=1.4):
    n = int(SR*dur); t = np.arange(n)/SR
    return band_noise(n, 150, 2500)*np.sin(np.pi*t/dur)**3
def lever():
    """levetta dello specchietto: scatto plastico secco"""
    return clack(0.55)*1.2 + 0.5*click()[:int(SR*0.12)]

def sizzle(dur, g_hiss=0.5):
    """stellina accesa: crepitio fitto + fruscio"""
    n = int(SR*dur); t = np.arange(n)/SR
    e = np.minimum(1, t/0.08)*np.minimum(1, (dur - t)/0.3)
    return (fizz(dur)*0.9 + band_noise(n, 2500, 11000)*g_hiss*(0.7 + 0.3*np.sin(2*np.pi*5.3*t)))*e

def blub(f0=420, f1=1100, dur=0.09):
    """bollicina che si stacca: piccolo 'plop' che sale di tono"""
    n = int(SR*dur); t = np.arange(n)/SR
    f = np.geomspace(f0, f1, n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n, 0.002, 0.03)
def laser(dur=0.95):
    n = int(SR*dur); t = np.arange(n)/SR
    f = 1800 + 300*np.sin(2*np.pi*11*t)
    return (0.5*np.sin(2*np.pi*np.cumsum(f)/SR) + 0.3*band_noise(n, 3000, 9000))*np.minimum(1, t/0.03)*np.minimum(1, (dur - t)/0.08)

OUTRO = 38.45
# --- intro: stappo, versata, bollicine
add(0.0, cork_pop(), 0.28); add(0.15, pour(1.2), 0.1); add(0.25, fizz(8.0), 0.05)
for i in range(10): add(0.5 + i*0.37, blub(500 + 40*i, 1300), 0.07)
add(0.1, pop(), 0.14)
add(2.64, pop(), 0.18); add(3.1, pop(), 0.14)
# --- domanda
add(4.3, blip(500, 1000, 0.15), 0.22); add(4.32, blip(700, 1200), 0.28); add(5.84, blip(700, 1300), 0.28)
add(6.88, pop(), 0.16)
for i in range(4): add(7.0 + i*0.18, tick(), 0.12)
# --- lente: gas sciolto
add(8.45, whoosh(0.7), 0.22); add(8.55, sweep(0.7), 0.12); add(8.6, pop(), 0.14)
add(10.48, suck(1.2), 0.08); add(11.6, wobble(0.5), 0.12); add(12.05, bloop(), 0.3); add(12.1, buzz(), 0.18)
add(12.66, pop(), 0.18); add(12.7, tink(1.2), 0.08)
add(14.0, whoosh(0.5), 0.2); add(14.3, tink(), 0.1); add(14.75, blub(300, 700, 0.3), 0.12); add(15.35, bloop(), 0.26)
# --- pelucchio, strofinaccio, sacca d'aria
add(16.0, pop(), 0.18); add(16.05, sweep(0.5), 0.1); add(16.4, pop(), 0.14)
add(18.2, whoosh(0.6), 0.2); add(18.35, scratch() if 'scratch' in globals() else whoosh(0.3), 0.08)
add(19.84, pop(), 0.16); add(20.0, pop(), 0.14)
# --- il gas entra, la gonfia, si stacca
add(21.6, suck(1.4), 0.1); add(22.9, wobble(0.7), 0.12)
for i, d in enumerate([23.64 + 0.9*i for i in range(2)] + [25.15 + 0.3*i for i in range(9)]):
    add(d, blub(380 + 25*i, 1150 + 20*i), 0.26 if i < 2 else 0.18)
add(23.66, pop(), 0.1)
for i in range(6): add(25.2 + i*0.17, tick(), 0.12)
add(26.72, ding(), 0.2)
# --- salendo cresce
add(27.7, whoosh(0.5), 0.2); add(28.0, powerup(), 0.12); add(28.85, pop(), 0.16)
for i in range(6): add(27.9 + i*0.28, blub(300 - 25*i, 800 - 60*i, 0.12), 0.1)
# --- segni incisi (laser)
add(29.65, whoosh(0.5), 0.2); add(29.7, pop(), 0.14)
add(31.0, laser(0.95), 0.1)
for i in range(10): add(31.0 + i*0.09, tick(), 0.1)
add(31.95, fizz(1.3), 0.05); add(32.0, chime(), 0.14)
# --- finale
add(33.33, whoosh(0.5), 0.18); add(33.36, cork_pop(), 0.2); add(33.5, fizz(4.5), 0.04)
add(33.38, blip(700, 1200), 0.22); add(33.53, blip(700, 1300), 0.22)
add(34.4, ding(), 0.3); add(34.45, shimmer(), 0.18)
add(35.94, pop(), 0.2); add(36.1, pop(), 0.2)
add(OUTRO + 1.22, click(), 0.25)
pk = np.max(np.abs(out)); out = out/pk*0.9 if pk > 0.9 else out
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok')

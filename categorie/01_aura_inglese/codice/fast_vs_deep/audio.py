import numpy as np, wave
import video as V

SR, D = 48000, V.DUR
N = int(SR * D); t = np.arange(N) / SR
out = np.zeros(N)
rng = np.random.default_rng(3)

def add(sig, at, gain=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[: j - i] * gain

def env(n, a=0.002, d=0.2):
    x = np.arange(n) / SR
    return np.minimum(1, x / a) * np.exp(-x / d)

def lowpass(x, k):  # simple one-pole
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc); y[i] = acc
    return y

# pad: minor until the end lines, then major
def pad(freqs, t0, t1, g):
    n = int((t1 - t0) * SR); x = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * x) * 0.6 + np.sin(4 * np.pi * f * x + 1) * 0.2 for f in freqs)
    e = np.minimum(1, x / 1.2) * np.minimum(1, (x[-1] - x) / 0.8 + 1e-9)
    add(s * e * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * x)), t0, g)
# (pad rimosso: ora la musica è una traccia separata)


# left floors: quick dry "tok"
for tt in V.left_t:
    n = int(0.08 * SR); x = np.arange(n) / SR
    add((np.sin(2 * np.pi * 820 * x) + 0.5 * rng.standard_normal(n)) * env(n, 0.001, 0.02), tt, 0.35)
# right floors: heavy thud
for tt in V.right_t:
    n = int(0.5 * SR); x = np.arange(n) / SR
    f = 110 * np.exp(-x * 3)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.18), tt, 0.7)
# digging scrapes
n = int(0.22 * SR)
scrape = lowpass(rng.standard_normal(n), 0.25) * env(n, 0.03, 0.08)
for tt in np.arange(V.DIG0 + 0.2, V.DIG1, 0.52):
    add(scrape, tt, 0.6)
# heartbeat suspense
for tt in np.arange(7.7, 10.8, 0.85):
    for k, g in ((0, 0.8), (0.18, 0.5)):
        m = int(0.25 * SR); x = np.arange(m) / SR
        add(np.sin(2 * np.pi * 55 * x) * env(m, 0.003, 0.09), tt + k, g)
# quake rumble
a, b = V.QUAKE, 14.2
m = int((b - a) * SR); x = np.arange(m) / SR
rum = lowpass(rng.standard_normal(m), 0.01) * 8
add(rum * np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 0.7, a, 0.9)
# debris impacts
for r in V.rubble:
    m = int(0.4 * SR)
    hit = lowpass(rng.standard_normal(m), 0.08) * env(m, 0.001, 0.09) * 3
    add(hit, V.COLLAPSE + r["delay"] + 0.9, 0.5)
# booms on the final lines
for tt in (14.4, 15.8):
    m = int(1.6 * SR); x = np.arange(m) / SR
    f = 70 * np.exp(-x * 1.2) + 30
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(m, 0.002, 0.6)
    boom += lowpass(rng.standard_normal(m), 0.05) * env(m, 0.001, 0.08) * 2
    add(boom, tt, 0.9)

out *= np.minimum(1, (D - t) / 0.5)
out = out / np.max(np.abs(out)) * 0.89
st = np.repeat((out * 32767).astype(np.int16)[:, None], 2, axis=1)
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print("ok")

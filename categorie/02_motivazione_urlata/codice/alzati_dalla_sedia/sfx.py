import numpy as np, wave
SR, D = 48000, 21.0
N = int(SR * D); out = np.zeros(N); rng = np.random.default_rng(2)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += sig[: j - i] * g
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def lp(x, k):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += k * (v - acc); y[i] = acc
    return y
def noise(sec): return rng.standard_normal(int(sec * SR))
def tone(f0, f1, sec, d):
    n = int(sec * SR); x = np.arange(n) / SR; f = f0 * (f1 / f0) ** (x / sec)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, d)
def hit(at, g=1.0):  # punchy impact for shouted words
    add(np.tanh(tone(90, 40, 0.6, 0.18) * 3), at, 0.7 * g)
    add(lp(noise(0.2), 0.3) * env(int(0.2 * SR), 0.001, 0.03) * 2, at, 0.4 * g)
def whoosh(at, sec=0.35, g=0.5):
    n = int(sec * SR); add(lp(noise(sec), 0.12) * np.sin(np.pi * np.arange(n) / n) * 3, at - sec, g)
def step(at, g): add(lp(noise(0.1), 0.2) * env(int(0.1 * SR), 0.001, 0.025) * 2, at, g)

for t in (0.32, 3.6, 7.84, 11.32, 12.52, 14.56): hit(t)
for t in (2.6, 5.0, 6.5, 8.4, 12.3): whoosh(t)
add(np.tanh(tone(160, 70, 0.4, 0.06) * 3) + (noise(0.4) - lp(noise(0.4), 0.3)) * env(int(0.4 * SR), 0.001, 0.05), 5.95, 0.5)  # phone smash
add(np.tanh(tone(110, 50, 0.4, 0.1) * 3), 7.8, 0.6)                                                                     # door
t = 8.6
while t < 15.3:  # footsteps: walking, then running
    step(t, 0.35); t += 0.35 if t < 12.3 else 0.2
ticks = np.linspace(8.7, 11.3, 26)                                                                                       # counter ticks
for t in ticks: add(tone(1800, 1700, 0.03, 0.008), t, 0.12)
add(tone(1200, 2400, 0.4, 0.2), 11.32, 0.15)                                                                             # 10.000 ding
whoosh(16.0, 0.6, 0.6)
add(np.tanh(tone(70, 35, 2.5, 0.9) * 1.5), 16.3, 0.6)                                                                    # soft final boom
out *= np.minimum(1, (D - np.arange(N) / SR) / 0.6)
out = out / np.max(np.abs(out)) * 0.9
st = np.repeat((out * 32767).astype(np.int16)[:, None], 2, axis=1)
w = wave.open("sfx.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close(); print("ok")

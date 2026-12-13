import numpy as np, wave
SR, D = 48000, 31.0
N = int(SR * D); out = np.zeros(N); rng = np.random.default_rng(5)

def add(sig, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += sig[: j - i] * g
def env(n, a, d):
    x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def lp(x, k):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += k * (v - acc); y[i] = acc
    return y
def noise(sec): return rng.standard_normal(int(sec * SR))
def tone(f0, f1, sec, d, a=0.002):
    n = int(sec * SR); x = np.arange(n) / SR; f = f0 * (f1 / f0) ** (x / sec)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, a, d)
def boom(at, g=1.0):
    add(np.tanh(tone(80, 32, 2.0, 0.7) * 2), at, 0.9 * g)
    add(lp(noise(0.5), 0.06) * env(int(0.5 * SR), 0.001, 0.08) * 3, at, 0.6 * g)
def step(at, g=0.5): add(lp(noise(0.12), 0.15) * env(int(0.12 * SR), 0.001, 0.03) * 2, at, g)
def pop(at): add(tone(500, 1300, 0.07, 0.03), at, 0.25)

# room tone (scene A and C)
hum = lp(noise(D), 0.004) * 6
mask = np.ones(N); mask[int(9 * SR):int(18 * SR)] = 0.3; mask[int(23 * SR):int(24.4 * SR)] = 0.05
add(hum * mask, 0, 0.12)
# scene A
for k in range(6): step(0.6 + k * 0.35)
add(np.tanh(tone(120, 45, 0.5, 0.15) * 3), 3.3, 0.8)                       # slam on the desk
add((noise(0.9) - lp(noise(0.9), 0.3)) * env(int(0.9 * SR), 0.01, 0.25), 3.32, 0.35)  # papers fly
for t in (3.3, 5.0, 6.6): pop(t)
add(np.tanh(tone(90, 50, 0.4, 0.12) * 2), 6.6, 0.5)                        # finger point
# scene B: clock ticking faster and faster + page flips
t, dt = 9.1, 0.5
while t < 16.2:
    add(tone(2400, 2200, 0.03, 0.006), t, 0.18); t += dt; dt = max(0.055, dt * 0.93)
for t in np.arange(9.6, 16.0, 0.9):
    add((noise(0.25) - lp(noise(0.25), 0.2)) * env(int(0.25 * SR), 0.02, 0.06), t, 0.25)
# transition
add(lp(noise(1.2), 0.08) * np.linspace(0, 1, int(1.2 * SR)) ** 2 * 3, 15.3, 0.5)  # whoosh in
boom(16.55, 0.9)
# scene C
for k in range(7): step(18.5 + k * 0.33, 0.45)
for t in (21.0, 24.9, 26.1): pop(t)
n = int(1.2 * SR); x = np.arange(n) / SR                                    # chair creak
creak = np.sin(2 * np.pi * (320 + 120 * np.sin(2 * np.pi * 7 * x)) * x) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * x))
add(creak * np.minimum(1, x / 0.1) * np.minimum(1, (x[-1] - x) / 0.2) * 0.5, 23.2, 0.35)
boom(24.4, 1.0)
add(np.tanh(tone(150, 60, 0.3, 0.08) * 2), 25.1, 0.6)                      # folder hits the floor
boom(28.3, 0.8); boom(29.3, 1.0)

out *= np.minimum(1, (D - np.arange(N) / SR) / 0.6)
out = out / np.max(np.abs(out)) * 0.9
st = np.repeat((out * 32767).astype(np.int16)[:, None], 2, axis=1)
w = wave.open("sfx.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print("ok")

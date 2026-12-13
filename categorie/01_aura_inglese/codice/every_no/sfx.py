import sys, numpy as np, wave
sys.path.insert(0, "/home/claude/chair"); sys.path.insert(0, "/home/claude/nobrick")
SR, D = 48000, 30.0
N = int(SR * D); out = np.zeros(N); rng = np.random.default_rng(8)
REJ = [1.0, 2.7, 4.2, 5.4, 6.4, 7.2, 7.85, 8.4, 8.85, 9.25, 9.6, 9.9, 10.2, 10.5]

def add(sig, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += sig[: j - i] * g
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def lp(x, k):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += k * (v - acc); y[i] = acc
    return y
def noise(sec): return rng.standard_normal(int(sec * SR))
def tone(f0, f1, sec, d, a=0.002):
    n = int(sec * SR); x = np.arange(n) / SR; f = f0 * (f1 / f0) ** (x / sec)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, a, d)
def knock(at):
    for k in range(3): add(np.tanh(tone(180, 90, 0.12, 0.03) * 3) + lp(noise(0.12), 0.3) * env(int(0.12 * SR), 0.001, 0.02), at + k * 0.13, 0.5)
def slam(at, g=1.0):
    add(np.tanh(tone(110, 40, 0.5, 0.12) * 4), at, 0.8 * g)
    add(lp(noise(0.3), 0.2) * env(int(0.3 * SR), 0.001, 0.05) * 2, at, 0.5 * g)
def thud(at, g=0.5): add(np.tanh(tone(140, 70, 0.25, 0.06) * 2), at, g)
def boom(at, g=1.0):
    add(np.tanh(tone(80, 32, 2.0, 0.7) * 2), at, 0.9 * g)
    add(lp(noise(0.5), 0.06) * env(int(0.5 * SR), 0.001, 0.08) * 3, at, 0.6 * g)
def pop(at): add(tone(500, 1300, 0.07, 0.03), at, 0.22)

# night ambience: wind + far traffic
amb = lp(noise(D), 0.003) * 7
m = np.ones(N); m[int(19 * SR):] = 1.3; m[int(25.2 * SR):int(25.6 * SR)] = 0.1
add(amb * m, 0, 0.12)
for i, r in enumerate(REJ):
    gap = (REJ[i + 1] - r) if i < len(REJ) - 1 else 1.2
    if i < 4: knock(r - 0.45)
    add(tone(300, 260, 0.25, 0.1) * 0.3, r, 0.3)               # door creaks open
    pop(r + 0.05)
    slam(r + gap * 0.55, 1.0 if i < 6 else 0.7)
    thud(r + 0.75, 0.45)                                         # NO brick hits the pile
# building montage: bricks placed faster and faster
nb = 36
for k in range(nb):
    thud(12.0 + 6.0 * k / nb, 0.35)
add(lp(noise(1.0), 0.08) * np.linspace(0, 1, SR) ** 2 * 3, 17.8, 0.5)   # whoosh
boom(19.0, 0.7)
for k in range(9): add(lp(noise(0.1), 0.15) * env(int(0.1 * SR), 0.001, 0.03) * 2, 19.3 + k * 0.28, 0.35)  # footsteps
knock(22.4)
add(tone(260, 200, 0.6, 0.3) * 0.4, 22.9, 0.4)                   # door opens
pop(23.4); pop(25.6)
boom(25.6, 1.0)
boom(27.0, 0.6); boom(28.0, 1.0)
out *= np.minimum(1, (D - np.arange(N) / SR) / 0.6)
out = out / np.max(np.abs(out)) * 0.9
st = np.repeat((out * 32767).astype(np.int16)[:, None], 2, axis=1)
w = wave.open("sfx.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print("ok")

# Phonk-style "aura" beat, 130 BPM, made from scratch (no samples)
import numpy as np, wave
SR, D = 48000, 20.0
N = int(SR * D); out = np.zeros(N)
BPM = 130; STEP = 60 / BPM / 4
rng = np.random.default_rng(11)

def add(sig, at, g):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += sig[: j - i] * g

def e(n, a, d):
    x = np.arange(n) / SR
    return np.minimum(1, x / a) * np.exp(-x / d)

def k808(f0, dur=0.55):
    n = int(dur * SR); x = np.arange(n) / SR
    f = f0 * (1 + 2.5 * np.exp(-x * 40))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * e(n, 0.002, 0.28)
    return np.tanh(s * 3)

def bell(f):  # phonk cowbell: two detuned squares, quick decay
    n = int(0.22 * SR); x = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * f * x)) + np.sign(np.sin(2 * np.pi * f * 1.48 * x))
    s = s - np.convolve(s, np.ones(6) / 6, "same")  # thin it out
    return s * e(n, 0.001, 0.07)

def hat(n_ms=30):
    n = int(n_ms / 1000 * SR); s = rng.standard_normal(n)
    return (s - np.convolve(s, np.ones(4) / 4, "same")) * e(n, 0.0005, 0.012)

def snare():
    n = int(0.25 * SR); x = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.8 + np.sin(2 * np.pi * 190 * x)) * e(n, 0.001, 0.07)

D4 = 293.66
mel = [1, 0, 1.19, 0, 1.5, 0, 1.33, 1.19, 1, 0, 1.19, 0, 0.89, 0, 1, 0]   # D minor riff, 16 steps
kick = [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0]
bass = [73.4, 73.4, 73.4, 58.3]   # D D D Bb, one per bar

steps = int(D / STEP)
for s in range(steps):
    t = s * STEP; bar, st = divmod(s, 16)
    quiet = 10.8 <= t < 11.0                      # silence before the quake
    tension = 7.6 <= t < 10.8                     # stripped down, only hats + low bell
    drop = 11.0 <= t < 14.2
    if quiet: continue
    if kick[st] and not tension:
        add(k808(bass[bar % 4] * (0.75 if drop else 1)), t, 0.9 if drop else 0.7)
    if st in (4, 12) and t > 1.0 and not tension:
        add(snare(), t, 0.35)
    if t > 0.4:
        add(hat(22 if st % 2 else 32), t, 0.12 if st % 2 else 0.18)
        if drop and st % 2: add(hat(15), t + STEP / 2, 0.08)   # rolling hats in the drop
    if mel[st] and t > 1.4:
        g = 0.10 if tension else 0.18
        add(bell(D4 * 2 * mel[st]), t, g)

out *= np.minimum(1, (D - np.arange(N) / SR) / 1.0)   # 1 s fade out
out = out / np.max(np.abs(out)) * 0.9
w = wave.open("music.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print("ok")

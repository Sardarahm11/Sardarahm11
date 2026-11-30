#!/usr/bin/env python3
"""Synthesizes an SFX + instrument library to /home/claude/toolkit/sfx (48 kHz stereo WAV)."""
import numpy as np, os
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; D = "/home/claude/toolkit/sfx"; os.makedirs(D, exist_ok=True)
rng = np.random.default_rng(7)
t_ = lambda d: np.arange(int(SR * d)) / SR
def bp(x, lo, hi, o=4): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=4): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=4): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def env(n, a, r, curve=3):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** curve; return e
def verb(x, size=1.6, mix=0.25):
    n = int(SR * size); ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n)); ir = lp(ir, 7000)
    w = fftconvolve(x, ir); w /= np.max(np.abs(w)) + 1e-9
    d = np.pad(x, (0, len(w) - len(x))); return d * (1 - mix) + w * mix * np.max(np.abs(x))
def save(name, x, width=0.0):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    if width:
        dl = int(SR * 0.012); r = np.pad(x, (dl, 0))[:len(x)]; L = x; R = x * (1 - width) + r * width
    else: L = R = x
    wavfile.write(f"{D}/{name}.wav", SR, (np.stack([L, R], 1) * 32767).astype(np.int16)); print("sfx", name)

def sweep_noise(d, f0, f1, rev=False):
    n = int(SR * d); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    fs = np.geomspace(f0, f1, n // seg + 1)
    for i in range(0, n, seg):
        f = fs[i // seg]; out[i:i + seg] = bp(x[max(0, i - 2048):i + seg], f * 0.6, min(f * 1.6, 20000), 2)[-len(x[i:i + seg]):]
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    if rev: e = np.linspace(0, 1, n) ** 3
    return out * e

save("whoosh", verb(sweep_noise(0.55, 300, 6000), 0.8, 0.2), 0.6)
save("whoosh_down", verb(sweep_noise(0.5, 7000, 250), 0.8, 0.2), 0.6)
save("whoosh_fast", sweep_noise(0.25, 600, 9000), 0.5)
t = t_(2.5); rs = sweep_noise(2.5, 200, 9000, rev=True) + 0.4 * np.sin(2 * np.pi * np.cumsum(np.geomspace(80, 900, len(t))) / SR) * np.linspace(0, 1, len(t)) ** 2
save("riser", verb(rs, 1.2, 0.3), 0.5)
x = hp(rng.standard_normal(int(SR * 1.8)), 3000) * np.linspace(0, 1, int(SR * 1.8)) ** 4; save("reverse_cymbal", x, 0.7)
t = t_(1.6); f = 120 * np.exp(-t * 6) + 38; bm = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5)
bm += lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 18) * 0.6; save("boom", verb(np.tanh(bm * 2), 1.5, 0.3), 0.3)
t = t_(1.2); kc = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * dk) for fr, dk in [(2100, 5), (2650, 6), (3400, 7), (4200, 8), (5100, 9)])
kc[:int(SR * 0.08)] += bp(rng.standard_normal(int(SR * 0.08)), 800, 5000) * 1.5
dr = np.zeros(len(t)); s0 = int(SR * 0.0); dr[s0:s0 + int(SR * 0.12)] = bp(rng.standard_normal(int(SR * 0.12)), 200, 2500) * np.exp(-t_(0.12) * 25)
save("ka_ching", verb(kc * 0.8 + dr, 0.9, 0.2), 0.4)
t = t_(0.18); pp = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 30) + 300) / SR) * np.exp(-t * 35); save("pop", pp)
t = t_(0.05); save("tick", bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 120))
t = t_(0.12); save("tap", lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 60) + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 50))
t = t_(2.0); sh = sum(np.sin(2 * np.pi * fr * t + rng.uniform(0, 6)) * np.exp(-t * 1.5) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t + k)) for k, fr in enumerate([2093, 2637, 3136, 4186, 5274]))
save("shimmer", verb(sh * env(len(t), 0.15, 1.2), 1.8, 0.4), 0.7)
t = t_(2.5); bl = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * (2 + k)) for k, fr in enumerate([880, 880 * 2.76, 880 * 5.4, 1318.5, 1318.5 * 2.76]))
save("bells", verb(bl, 2.0, 0.35), 0.5)
t = t_(0.35); save("glitch", np.sign(np.sin(2 * np.pi * 220 * t * (1 + 3 * (rng.random(len(t)) > 0.97)))) * (rng.random(len(t)) > 0.3) * np.exp(-t * 8) * 0.6)
t = t_(0.6); save("swipe", bp(rng.standard_normal(len(t)), 1500, 7000) * np.sin(np.linspace(0, np.pi, len(t))) ** 3, 0.6)
t = t_(0.25); save("notification", (np.sin(2 * np.pi * 1318.5 * t) * (t < 0.1) + np.sin(2 * np.pi * 1760 * t) * (t >= 0.1)) * np.exp(-((t % 0.1)) * 20))

# Instruments
def ks(freq, d=1.5, damp=0.996):
    n = int(SR * d); N = int(SR / freq); buf = rng.uniform(-1, 1, N); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % N]; buf[i % N] = damp * 0.5 * (buf[i % N] + buf[(i + 1) % N])
    return out
for nm, fr in [("oud_D3", 146.8), ("oud_A3", 220.0), ("oud_D4", 293.7)]:
    save(nm, verb(lp(ks(fr, 1.8), 4000), 1.2, 0.25), 0.3)
t = t_(2.0); vib = 1 + 0.008 * np.sin(2 * np.pi * 5.2 * t)
ney = np.sin(2 * np.pi * np.cumsum(440 * vib) / SR) + 0.25 * np.sin(2 * np.pi * np.cumsum(880 * vib) / SR)
ney = ney * 0.85 + bp(rng.standard_normal(len(t)), 600, 3000) * 0.25; save("ney_A4", verb(ney * env(len(t), 0.25, 0.6), 1.6, 0.35), 0.4)
t = t_(0.6); save("darbuka_doum", np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 4) + 70) / SR) * np.exp(-t * 7))
t = t_(0.2); save("darbuka_tek", bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 40) + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 45) * 0.5)
t = t_(1.4); save("808", np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(55 + 120 * np.exp(-t * 25)) / SR) * np.exp(-t * 2.2)))
t = t_(0.3); cl = np.zeros(len(t))
for k in range(3):
    s0 = int(SR * k * 0.011); burst = bp(rng.standard_normal(int(SR * 0.02)), 900, 5000); cl[s0:s0 + len(burst)] += burst
cl = cl + bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 18); save("clap", verb(cl, 0.6, 0.2), 0.3)
t = t_(0.08); save("hat_closed", hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 70))
t = t_(0.4); save("hat_open", hp(rng.standard_normal(len(t)), 6500) * np.exp(-t * 9))
t = t_(0.5); save("kick", np.sin(2 * np.pi * np.cumsum(50 + 150 * np.exp(-t * 40)) / SR) * np.exp(-t * 8))
t = t_(4.0); pad = sum(np.sin(2 * np.pi * fr * t * (1 + 0.003 * np.sin(2 * np.pi * 0.3 * t + k))) for k, fr in enumerate([220, 261.6, 329.6, 392]))
save("pad_Am7", verb(lp(pad, 3000) * env(len(t), 1.0, 1.5, 1), 2.5, 0.4), 0.8)
print("SFX DONE")

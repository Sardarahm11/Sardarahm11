#!/usr/bin/env python3
"""Royalty-free music beds, synthesized locally -> /home/claude/toolkit/music/*.wav (48k stereo, ~-16 LUFS, loopable bars).
python3 make_music.py [seconds]   (default 48)"""
import numpy as np, os, sys
from functools import lru_cache
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; D = "/home/claude/toolkit/music"; os.makedirs(D, exist_ok=True)
LEN = float(sys.argv[1]) if len(sys.argv) > 1 else 48.0
rng = np.random.default_rng(3)
def T(d): return np.arange(int(SR * d)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR / 2 - 100), "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def adsr(n, a=.01, d=.1, s=.7, r=.2):
    e = np.full(n, s, float); A, Dd, R = int(a * SR), int(d * SR), int(r * SR)
    A = min(A, n); e[:A] = np.linspace(0, 1, A)
    e[A:A + Dd] = np.linspace(1, s, len(e[A:A + Dd]))
    if R and n > R: e[-R:] *= np.linspace(1, 0, R)
    return e

# ---------- instruments ----------
@lru_cache(None)
def kick(): t = T(.45); return np.sin(2 * np.pi * np.cumsum(48 + 140 * np.exp(-t * 35)) / SR) * np.exp(-t * 7)
@lru_cache(None)
def snare(): t = T(.3); return bp(rng.standard_normal(len(t)), 1200, 8000) * np.exp(-t * 16) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .5
@lru_cache(None)
def clap():
    t = T(.3); x = np.zeros(len(t))
    for k in range(3):
        s = int(SR * k * .012); b = bp(rng.standard_normal(int(SR * .015)), 900, 5000); x[s:s + len(b)] += b
    return x + bp(rng.standard_normal(len(t)), 900, 5000) * np.exp(-t * 15) * .8
@lru_cache(None)
def hat(o=False): t = T(.35 if o else .06); return hp(rng.standard_normal(len(t)), 7000, 4) * np.exp(-t * (8 if o else 75)) * .5
@lru_cache(None)
def doum(): t = T(.5); return np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 6)) / SR) * np.exp(-t * 6)
@lru_cache(None)
def tek(): t = T(.15); return bp(rng.standard_normal(len(t)), 1800, 7000) * np.exp(-t * 45) + np.sin(2 * np.pi * 430 * t) * np.exp(-t * 50) * .5
@lru_cache(None)
def boom(): t = T(2.5); return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(30 + 60 * np.exp(-t * 5)) / SR) * np.exp(-t * 1.6))
def b808(n, d): t = T(d); return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(hz(n) * (1 + 1.5 * np.exp(-t * 30))) / SR)) * adsr(len(t), .005, .2, .8, .15)
def pad(notes, d):
    t = T(d); x = np.zeros(len(t))
    for n in notes:
        for det in (-0.08, 0, 0.08):
            f = hz(n) * 2 ** (det / 12); ph = 2 * np.pi * f * t + rng.uniform(0, 6)
            x += (np.sin(ph) + .3 * np.sin(2 * ph) + .15 * np.sin(3 * ph))
    return lp(x, 2500) * adsr(len(t), min(.8, d / 3), .3, .9, min(1.0, d / 3)) / (len(notes) * 3)
def saw(n, d, cut=3000, a=.005, r=.1):
    t = T(d); f = hz(n); x = sum(((-1) ** (k + 1)) * np.sin(2 * np.pi * k * f * t) / k for k in range(1, int(min(40, 12000 / f))))
    return lp(x, cut, 2) * adsr(len(t), a, .1, .6, r)
def epiano(n, d):
    t = T(d); f = hz(n); mod = np.sin(2 * np.pi * f * t) * 1.6 * np.exp(-t * 3)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.6) * adsr(len(t), .003, .1, 1, .08)
@lru_cache(None)
def pluck_ks(n, d=1.6, damp=.996):
    N = int(SR / hz(n)); buf = list(rng.uniform(-1, 1, N)); out = np.zeros(int(SR * d))
    for i in range(len(out)):
        j = i % N; out[i] = buf[j]; buf[j] = damp * .5 * (buf[j] + buf[(j + 1) % N])
    return lp(out, 5000)
def pluck(n, d=1.2): return pluck_ks(n)[:int(SR * d)] * adsr(int(SR * d), .001, .05, 1, .05)
def ney(n, d):
    t = T(d); v = 1 + .007 * np.sin(2 * np.pi * 5 * t) * np.clip(t * 2, 0, 1); f = hz(n)
    x = np.sin(2 * np.pi * np.cumsum(f * v) / SR) + .25 * np.sin(2 * np.pi * np.cumsum(2 * f * v) / SR)
    return (x + bp(rng.standard_normal(len(t)), 800, 3500) * .2) * adsr(len(t), .2, .2, .8, .3)
def bell(n, d=2):
    t = T(d); f = hz(n); return sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * (2 + k * 1.5)) * a for k, (r, a) in enumerate([(1, 1), (2.76, .5), (5.4, .25), (8.9, .1)]))

# ---------- mixing ----------
class Track:
    def __init__(s, bpm, length=LEN): s.bpm = bpm; s.beat = 60 / bpm; s.n = int(SR * length); s.L = np.zeros(s.n); s.R = np.zeros(s.n)
    def add(s, x, beat, gain=1.0, pan=0.0):
        i = int(beat * s.beat * SR)
        if i >= s.n: return
        x = x[:s.n - i] * gain; s.L[i:i + len(x)] += x * (1 - max(0, pan)); s.R[i:i + len(x)] += x * (1 + min(0, pan))
    @property
    def beats(s): return int(s.n / SR / s.beat)
def reverb(x, size=2.0, mix=.25):
    n = int(SR * size); ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 6, n)); ir = lp(ir, 6000) / 30
    return x * (1 - mix) + fftconvolve(x, ir)[:len(x)] * mix
def master(tr, name, verb=.2, size=2.0, fade_in=.05):
    L, R = reverb(tr.L, size, verb), reverb(tr.R, size * 1.07, verb)
    m = np.stack([L, R], 1); m = np.tanh(m / (np.max(np.abs(m)) + 1e-9) * 1.4)
    fi = int(SR * fade_in); fo = int(SR * 2.5); m[:fi] *= np.linspace(0, 1, fi)[:, None]; m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    try:
        import pyloudnorm as pyln; meter = pyln.Meter(SR); g = 10 ** ((-16 - meter.integrated_loudness(m)) / 20); m = m * g
    except Exception: m = m / np.max(np.abs(m)) * .7
    m = np.clip(m, -.97, .97); wavfile.write(f"{D}/{name}.wav", SR, (m * 32767).astype(np.int16)); print("music", name)

# progressions (MIDI roots) ------------------------------------------------
AM_F_C_G = [[57, 60, 64], [53, 57, 60], [48, 52, 55, 60], [55, 59, 62]]

def cinematic_gold():
    t = Track(72)
    for bar in range(t.beats // 4 + 1):
        ch = AM_F_C_G[bar % 4]; b = bar * 4
        t.add(pad([n + 12 for n in ch] + [ch[0]], 4 * t.beat + 1), b, .9, 0)
        t.add(b808(ch[0] - 24, 4 * t.beat), b, .5)
        if bar % 2 == 0: t.add(boom(), b, .6)
        for k in range(8):
            if bar >= 2: t.add(bell(ch[k % len(ch)] + 24, 1.2), b + k * .5, .07, (-.5 if k % 2 else .5))
        if bar >= 4:
            for k in range(4): t.add(kick(), b + k, .35) if k in (0, 2.5) else None
            t.add(snare(), b + 3, .25)
    master(t, "cinematic_gold", .35, 3.0, 1.5)

def trap_hype():
    t = Track(140); minor = [57, 60, 62, 64, 67, 69, 72]
    for bar in range(t.beats // 4 + 1):
        b = bar * 4; root = [45, 41, 48, 43][bar % 4]
        for p in (0, 1.5, 2.75): t.add(kick(), b + p, .8)
        t.add(b808(root, 1.4 * t.beat * 2), b, .9); t.add(b808(root, t.beat), b + 2.75, .7)
        t.add(clap(), b + 2, .7); t.add(snare(), b + 2, .3)
        for k in range(16 if bar % 4 != 3 else 12): t.add(hat(), b + k * .25, .35 + .15 * (k % 2 == 0), .3)
        if bar % 4 == 3:
            for k in range(8): t.add(hat(), b + 3 + k / 8, .3, .3)
        if bar % 2 == 0: t.add(hat(True), b + 1.5, .25, -.3)
        for k, s in enumerate([0, 3, 4, 3, 0, 2, 1, 0]):
            t.add(pluck(minor[s] + 12, .5) , b + k * .5, .22 * (bar >= 2), -.2)
    master(t, "trap_hype", .15, 1.5)

def arabic_oud_groove():
    t = Track(96); hijaz = [62, 63, 66, 67, 69, 70, 72, 74]  # D hijaz
    riff = [0, 1, 2, 1, 0, 1, 2, 3, 4, 3, 2, 1, 2, 1, 0, 0]
    for bar in range(t.beats // 4 + 1):
        b = bar * 4
        for p, k in [(0, doum), (1, tek), (1.5, doum), (2, tek), (3, tek), (3.5, tek)]: t.add(k(), b + p, .7, .1)
        for k in range(8): t.add(tek(), b + k * .5 + .25, .15, -.3)
        t.add(pad([50, 57, 62], 4 * t.beat + .5), b, .35)
        t.add(b808(38, 2 * t.beat), b, .45); t.add(b808(38, t.beat), b + 2.5, .35)
        if bar >= 1:
            for k in range(8): t.add(pluck(hijaz[riff[(bar * 8 + k) % 16]], .6), b + k * .5, .55, .25)
        if bar >= 4 and bar % 2 == 0: t.add(ney(hijaz[[4, 3, 2, 1][bar // 2 % 4]] + 12, 7 * t.beat), b, .3, -.3)
    master(t, "arabic_oud_groove", .25, 2.2)

def lofi_chill():
    t = Track(80); chords = [[62, 65, 69, 72], [55, 59, 62, 65], [60, 64, 67, 71], [57, 60, 64, 67]]
    for bar in range(t.beats // 4 + 1):
        b = bar * 4; ch = chords[bar % 4]
        for j, n in enumerate(ch): t.add(epiano(n, 3.5 * t.beat), b + j * .03, .28, (j - 1.5) * .2)
        t.add(epiano(ch[0] - 12, 2 * t.beat), b + 2.5, .2)
        for p in (0, 1.75, 2.5): t.add(kick(), b + p + .04, .55)
        for p in (1, 3): t.add(lp(snare(), 4000), b + p + .05, .4)
        for k in range(8): t.add(lp(hat(), 9000), b + k * .5 + (.08 if k % 2 else 0), .18, .3)
        t.add(b808(ch[0] - 24, 3 * t.beat) * .7, b, .5)
    crackle = (rng.random(t.n) > .9993) * rng.uniform(-.4, .4, t.n) + rng.standard_normal(t.n) * .004
    t.L += lp(crackle, 6000); t.R += lp(np.roll(crackle, 900), 6000)
    t.L = lp(t.L, 5500); t.R = lp(t.R, 5500)
    master(t, "lofi_chill", .2, 1.8)

def corporate_upbeat():
    t = Track(118); prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    for bar in range(t.beats // 4 + 1):
        b = bar * 4; ch = prog[bar % 4]
        t.add(pad([n + 12 for n in ch], 4 * t.beat + .3), b, .35)
        for k in range(8): t.add(pluck(ch[k % 3] + (12 if k % 4 > 1 else 24), .4), b + k * .5, .32, (-.4 if k % 2 else .4))
        t.add(b808(ch[0] - 24, .9 * t.beat), b, .6); t.add(b808(ch[0] - 24, .9 * t.beat), b + 2, .55)
        if bar >= 2:
            for k in range(4): t.add(kick(), b + k, .55)
            for p in (1, 3): t.add(clap(), b + p, .45)
            for k in range(4): t.add(hat(True), b + k + .5, .2, .3)
    master(t, "corporate_upbeat", .18, 1.6)

def tech_pulse():
    t = Track(124); seq = [45, 57, 52, 57, 48, 57, 55, 57]
    for bar in range(t.beats // 4 + 1):
        b = bar * 4; cut = 600 + 3500 * ((bar % 8) / 7)
        for k in range(16): t.add(saw(seq[k % 8] + 12, .22, cut), b + k * .25, .22, (-.35 if k % 2 else .35))
        for k in range(4): t.add(b808(33 + [0, 0, 3, 5][bar % 4], .45 * t.beat), b + k + .5, .45)
        if bar >= 2:
            for k in range(4): t.add(kick(), b + k, .7)
            for k in range(16): t.add(hat(), b + k * .25, .22 if k % 2 else .12, .2)
            t.add(clap(), b + 1, .3); t.add(clap(), b + 3, .3)
        if bar % 4 == 0: t.add(pad([57, 64, 69, 72], 8 * t.beat), b, .3)
    master(t, "tech_pulse", .2, 1.6)

def luxury_ambient():
    t = Track(60); ch = [[50, 57, 62, 66, 69], [47, 54, 59, 62, 66], [43, 50, 55, 59, 62], [45, 52, 57, 61, 64]]
    for bar in range(t.beats // 4 + 1):
        b = bar * 4; c = ch[bar % 4]
        t.add(pad(c, 4 * t.beat + 2), b, .9)
        for k, n in enumerate([c[-1] + 12, c[-2] + 12, c[-3] + 24]): t.add(bell(n, 3), b + k * 1.3 + .5, .12, (k - 1) * .5)
    master(t, "luxury_ambient", .45, 4.0, 2.0)

for fn in [cinematic_gold, trap_hype, arabic_oud_groove, lofi_chill, corporate_upbeat, tech_pulse, luxury_ambient]:
    fn()
print("MUSIC DONE")

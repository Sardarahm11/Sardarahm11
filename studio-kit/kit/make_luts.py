#!/usr/bin/env python3
"""Writes 33-point .cube LUTs to /home/claude/toolkit/luts. Apply: ffmpeg -vf lut3d=file.cube"""
import numpy as np, os
N = 33; D = "/home/claude/toolkit/luts"; os.makedirs(D, exist_ok=True)
g = np.linspace(0, 1, N)
B, G, R = np.meshgrid(g, g, g, indexing="ij")  # cube order: R fastest
def lum(r, g, b): return 0.2126 * r + 0.7152 * g + 0.0722 * b
def sc(x, k=1.0): return np.clip(0.5 + (x - 0.5) * k, 0, 1)
def scurve(x, k=0.15): return np.clip(x + k * np.sin((x - 0.5) * np.pi) * (1 - abs(2 * x - 1)) * 2, 0, 1)
def sat(r, g, b, s):
    l = lum(r, g, b); return [np.clip(l + (c - l) * s, 0, 1) for c in (r, g, b)]

def teal_orange(r, g, b):
    l = lum(r, g, b); sh = (1 - l) ** 2; hi = l ** 2
    r = r - 0.06 * sh + 0.08 * hi; g = g + 0.02 * sh + 0.02 * hi; b = b + 0.08 * sh - 0.07 * hi
    return [scurve(np.clip(c, 0, 1)) for c in sat(r, g, b, 1.1)]
def warm_gold(r, g, b):
    l = lum(r, g, b)
    r = r + 0.06 * l; g = g + 0.03 * l; b = b - 0.05 * l
    return [scurve(np.clip(c, 0, 1), 0.1) for c in sat(r, g, b, 1.05)]
def film_fade(r, g, b):
    r, g, b = sat(r, g, b, 0.85)
    return [np.clip(0.06 + c * 0.88, 0, 1) for c in (r + 0.01, g, b + 0.02)]
def cool_night(r, g, b):
    l = lum(r, g, b)
    r = r * 0.9; g = g * 0.97 + 0.02 * (1 - l); b = b * 1.05 + 0.05 * (1 - l)
    return [scurve(np.clip(c, 0, 1), 0.12) for c in sat(r, g, b, 0.95)]
def vivid_pop(r, g, b):
    return [scurve(c, 0.2) for c in sat(r, g, b, 1.35)]
def mono_gold(r, g, b):
    l = scurve(lum(r, g, b), 0.18)
    return [np.clip(l * 1.06 + 0.02, 0, 1), np.clip(l * 0.98, 0, 1), np.clip(l * 0.82, 0, 1)]

for name, fn in [("teal_orange", teal_orange), ("warm_gold", warm_gold), ("film_fade", film_fade),
                 ("cool_night", cool_night), ("vivid_pop", vivid_pop), ("mono_gold", mono_gold)]:
    r, g, b = fn(R.copy(), G.copy(), B.copy())
    with open(f"{D}/{name}.cube", "w") as f:
        f.write(f'TITLE "{name}"\nLUT_3D_SIZE {N}\n')
        for rr, gg, bb in zip(r.ravel(), g.ravel(), b.ravel()):
            f.write(f"{rr:.6f} {gg:.6f} {bb:.6f}\n")
    print("lut", name)

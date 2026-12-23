"""The kit's own small sounds, made from nothing: python make.py (writes the .wav files beside it)."""
import os
import wave

import numpy as np

SR, HERE, rnd = 22050, os.path.dirname(os.path.abspath(__file__)), np.random.default_rng(3)


def save(name, x):
    x = np.asarray(x) / (np.abs(x).max() + 1e-9) * .9
    x[-200:] *= np.linspace(1, 0, 200)
    with wave.open(os.path.join(HERE, name + '.wav'), 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def band(x, lo, hi):
    f = np.fft.rfft(x)
    q = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f * np.exp(-np.maximum(0, lo - q) / (lo * .3)) * np.exp(-np.maximum(0, q - hi) / (hi * .3)), len(x))


t = lambda s: np.arange(int(SR * s)) / SR
ring = lambda T, parts: sum(a * np.sin(2 * np.pi * f * T + i) * np.exp(-T * d) for i, (f, a, d) in enumerate(parts))
noise = lambda T: rnd.normal(size=len(T))

T = t(.09)                                                      # a pawl on a ratchet
save('tick', ring(T, [(2350, 1, 70), (3710, .7, 95), (5230, .4, 130)]) + .8 * band(noise(T), 1500, 6000) * np.exp(-T * 160))
T = t(.7)                                                       # steel on steel, thick
save('clang', ring(T, [(412, 1, 9), (673, .8, 11), (1130, .8, 14), (1874, .6, 19), (2790, .4, 26), (4120, .3, 40)]) + 1.6 * band(noise(T), 300, 5000) * np.exp(-T * 60))
T = t(.42)                                                      # a cord run off its drum: a whirr of clicks, faster and slower
ph = np.cumsum(38 + 75 * np.sin(np.pi * np.clip(T / .36, 0, 1))) / SR
save('cord', band(noise(T), 500, 3800) * (.18 + np.exp(-(ph % 1) * 7)) * np.sin(np.pi * np.clip(T / .42, 0, 1)) ** .5)
T = t(.55)                                                      # a breath
save('blow', band(noise(T), 350, 2100) * np.clip(T / .06, 0, 1) * np.exp(-np.maximum(0, T - .18) * 8))

# what the first Doom has no sounds for: a gun opened, a gun shut, a round pushed in
clack = lambda T, at, f, a: np.where(T > at, a * (ring(np.maximum(T - at, 0), [(f, 1, 55), (f * 1.71, .7, 75), (f * 2.63, .5, 100), (f * 4.1, .3, 140)]) + 1.3 * band(noise(T), 700, 5500) * np.exp(-np.maximum(T - at, 0) * 110)), 0)
slide = lambda T, a, b, k: k * band(noise(T), 900, 4200) * np.clip((T - a) / .02, 0, 1) * np.clip((b - T) / .03, 0, 1)
T = t(.30)
save('open', clack(T, .0, 620, 1) + slide(T, .02, .13, .35) + clack(T, .13, 430, 1.1))
T = t(.26)
save('shut', slide(T, .0, .08, .3) + clack(T, .07, 360, 1.5) + clack(T, .10, 910, .6))
T = t(.20)
save('load', slide(T, .0, .10, .4) + clack(T, .09, 1150, .7))

# a magazine: the palm that sends it home, and one let fall on a floor
T = t(.22)
save('slap', 1.3 * band(noise(T), 120, 1400) * np.exp(-T * 60) + clack(T, .012, 520, 1.0) + clack(T, .035, 1240, .45))
T = t(.55)
save('drop', clack(T, .0, 480, 1.3) + clack(T, .11, 640, .7) + clack(T, .19, 820, .4) + clack(T, .25, 900, .22) + .5 * band(noise(T), 150, 900) * np.exp(-T * 45))

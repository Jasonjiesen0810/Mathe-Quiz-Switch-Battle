#!/usr/bin/env python3
"""Eigene ruhige, warme Klaviermusik (rechtefrei, selbst erzeugt) für gefühlvolle Videos.
Aufruf: python3 tools/soft_music.py <ausgabe.wav> <dauer_s> [bpm=72]
Akkordfolge C – G – Am – F (Achtel-Arpeggio + weiche Fläche + leiser Bass), Schlussakkord C, Hall."""
import sys, wave, subprocess, os
import numpy as np
out, DUR = sys.argv[1], float(sys.argv[2]); BPM = float(sys.argv[3]) if len(sys.argv) > 3 else 72
SR = 48000; N = int((DUR + 3) * SR); mix = np.zeros(N, np.float32)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def piano(m, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR; fr = f(m)
    s = sum(a * np.sin(2 * np.pi * fr * k * t) * np.exp(-t * (1.6 + k * .9)) for k, a in ((1, 1), (2, .45), (3, .18), (4, .08)))
    att = np.minimum(1, t / .006); return (s * att * vel).astype(np.float32)
def pad(ms, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f(m) * t) + .3 * np.sin(2 * np.pi * f(m) * 2.003 * t) for m in ms)
    env = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2); return (s * env * vel).astype(np.float32)
def put(a, at):
    i = int(at * SR); j = min(N, i + len(a)); mix[i:j] += a[:j - i]
CH = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
beat = 60 / BPM; bar = 4 * beat; t = 0.0; k = 0
while t < DUR - bar * .5:
    c = CH[k % 4]; last = t + bar >= DUR - .2
    if last: c = CH[0]
    put(pad([x - 12 for x in c], bar + 1.2, .035), t)
    put(piano(c[0] - 24, bar + 1.5, .22), t)
    arp = [c[0], c[1], c[2], c[1] + 12, c[2] + 12, c[1] + 12, c[2], c[1]]
    for i, m in enumerate(arp if not last else arp[:3]):
        put(piano(m, 2.5, .16 if i else .2), t + i * beat / 2)
    if last: put(piano(c[0] + 12, 4, .2), t + 1.5 * beat); break
    t += bar; k += 1
mix /= max(1e-6, np.abs(mix).max()) / .8
tmp = out + ".dry.wav"
with wave.open(tmp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", f"aecho=0.8:0.7:60|180|320:0.35|0.25|0.15,lowpass=f=6500,afade=t=out:st={DUR - 1.2}:d=1.2,atrim=0:{DUR},loudnorm=I=-20:TP=-2", "-ar", str(SR), "-ac", "2", out], check=True)
os.remove(tmp); print("Musik", out, DUR, "s")

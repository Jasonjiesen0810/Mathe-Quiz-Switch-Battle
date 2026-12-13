#!/usr/bin/env python3
"""Kürzt Pausen in einer Sprachaufnahme (Schlag auf Schlag) und passt die Wort-Zeitstempel an.
Aufruf: python3 tools/tighten.py <ordner mit voice.wav, words.json, parts.json> [maxpause=0.15]
Überschreibt voice.wav / words.json / parts.json (Originale als *_orig)."""
import sys, os, json, wave, shutil
import numpy as np
d = sys.argv[1]; MAXP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
for f in ("voice.wav", "words.json", "parts.json"):
    o = os.path.join(d, f.replace(".", "_orig."))
    if not os.path.exists(o): shutil.copy(os.path.join(d, f), o)
with wave.open(os.path.join(d, "voice_orig.wav")) as w:
    sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).copy()
W = json.load(open(os.path.join(d, "words_orig.json"))); parts = json.load(open(os.path.join(d, "parts_orig.json")))
cuts = []  # (start, end) in Sekunden, die entfernt werden
for (w0, a0, b0), (w1, a1, b1) in zip(W, W[1:]):
    gap = a1 - b0
    if gap > MAXP:
        mid = b0 + gap / 2; rm = gap - MAXP
        cuts.append((mid - rm / 2, mid + rm / 2))
lead = W[0][1]
if lead > 0.12: cuts.insert(0, (0.0, lead - 0.08))
def shift(t):
    return t - sum(min(max(t - s, 0), e - s) for s, e in cuts)
keep, last = [], 0
fade = int(sr * 0.006)
for s, e in cuts:
    seg = a[int(last * sr):int(s * sr)].astype(np.float32)
    if len(seg) > 2 * fade: seg[-fade:] *= np.linspace(1, 0, fade); seg[:fade] *= np.linspace(0, 1, fade) if last > 0 else 1
    keep.append(seg); last = e
keep.append(a[int(last * sr):].astype(np.float32))
out = np.concatenate(keep).astype(np.int16)
with wave.open(os.path.join(d, "voice.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())
W2 = [[w, round(shift(a0), 3), round(shift(b0), 3)] for w, a0, b0 in W]
json.dump(W2, open(os.path.join(d, "words.json"), "w"))
json.dump({"parts": [round(shift(p), 3) for p in parts["parts"]], "dur": round(len(out) / sr, 3)}, open(os.path.join(d, "parts.json"), "w"))
print("vorher", round(len(a) / sr, 2), "s → nachher", round(len(out) / sr, 2), "s;", len(cuts), "Pausen gekürzt")

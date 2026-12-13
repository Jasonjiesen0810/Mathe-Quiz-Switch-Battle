#!/usr/bin/env python3
"""Wort-Zeitstempel für Einzelwort-Untertitel.
Aufruf (mit Whisper-venv): python tools/words.py drafts/NN_vo  → schreibt drafts/NN_vo/words.js (window.WORDS=[[wort,start,ende],…])
Die Wörter kommen aus dem Skript (richtige Schreibweise), die Zeiten aus faster-whisper."""
import sys, json, re, os
from faster_whisper import WhisperModel
vo = sys.argv[1]
script = json.load(open(os.path.join(vo, "script.json")))
words_script = [w for l in script["lines"] for p in l["parts"] for w in p["text"].split()]
m = WhisperModel("small.en", device="cpu", compute_type="int8")
import subprocess, numpy as np
raw = subprocess.run(["ffmpeg","-loglevel","error","-i",os.path.join(vo,"voiceover_raw.wav"),"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
segs, _ = m.transcribe(audio, word_timestamps=True, language="en")
heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
out, j = [], 0
for w in words_script:
    best = None
    for k in range(j, min(j + 4, len(heard))):
        if norm(heard[k][0]) == norm(w) or (norm(w) and norm(heard[k][0]).startswith(norm(w)[:3])):
            best = k; break
    if best is None and j < len(heard): best = j
    if best is None: out.append([w, out[-1][2] if out else 0, (out[-1][2] if out else 0) + .3]); continue
    out.append([w, round(heard[best][1], 3), round(heard[best][2], 3)]); j = best + 1
open(os.path.join(vo, "words.js"), "w").write("window.WORDS=" + json.dumps(out) + ";")
print(len(out), "Wörter;", len(heard), "gehört")

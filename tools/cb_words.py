"""Wortzeiten für eine lokal erzeugte Stimme (Chatterbox) im selben Format wie tools/eleven.py.
Aufruf (mit der Chatterbox-Umgebung, enthält faster-whisper):
  <cbenv>/bin/python tools/cb_words.py <stimmen-ordner> <text-script.json>
<stimmen-ordner> enthält voiceover_raw.wav (aus tools/voice_cb.py); <text-script.json> ist das ElevenLabs-Format
({"parts":[...]} mit [tags]). Ergebnis im Stimmen-Ordner: voice.wav (48 kHz), words.json [[wort,start,ende]],
parts.json {"parts":[Startzeit je Teil],"dur":...}. Die Wörter kommen aus dem Skript (richtige Schreibweise),
die Zeiten aus Whisper; nicht erkannte Wörter werden zwischen Nachbarn verteilt."""
import json, re, sys, os, difflib, subprocess
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel

d, scr = sys.argv[1], sys.argv[2]
src = os.path.join(d, 'voiceover_raw.wav') if os.path.exists(os.path.join(d, 'voiceover_raw.wav')) else os.path.join(d, 'inter.wav')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-ar', '48000', '-ac', '1', os.path.join(d, 'voice.wav')], check=True)
a, sr = sf.read(os.path.join(d, 'voice.wav'), dtype='float32')
parts = [re.sub(r'\[[a-z]+\]\s*', '', p).strip() for p in json.load(open(scr))['parts']]
ref = [w for p in parts for w in p.split()]
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
m = WhisperModel('small.en', device='cpu', compute_type='int8')
x = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
segs, _ = m.transcribe(x, language='en', word_timestamps=True, beam_size=5, initial_prompt=' '.join(parts))
H = [w for s in segs for w in s.words]
T = [None] * len(ref)
sm = difflib.SequenceMatcher(None, [norm(w) for w in ref], [norm(w.word) for w in H])
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
        for k in range(i2 - i1):
            T[i1 + k] = [H[j1 + k].start, H[j1 + k].end]
    elif tag == 'replace' and j2 > j1:          # ungleiche Anzahl: Zeitspanne gleichmäßig verteilen
        s0, s1 = H[j1].start, H[j2 - 1].end
        for k in range(i2 - i1):
            T[i1 + k] = [s0 + (s1 - s0) * k / (i2 - i1), s0 + (s1 - s0) * (k + 1) / (i2 - i1)]
miss = [i for i, t in enumerate(T) if t is None]
for i in miss:                                  # Lücken zwischen bekannten Nachbarn auffüllen
    lo = max([j for j in range(i) if T[j]], default=None); hi = min([j for j in range(i + 1, len(T)) if T[j]], default=None)
    s0 = T[lo][1] if lo is not None else 0.0; s1 = T[hi][0] if hi is not None else s0 + .4
    T[i] = [s0 + .02, max(s0 + .1, s1 - .02)]
W = [[w, round(t[0], 3), round(t[1], 3)] for w, t in zip(ref, T)]
starts, k = [], 0
for p in parts:
    starts.append(W[k][1]); k += len(p.split())
json.dump(W, open(os.path.join(d, 'words.json'), 'w'))
json.dump({'parts': starts, 'dur': round(len(a) / sr, 3)}, open(os.path.join(d, 'parts.json'), 'w'))
print(d, 'Wörter', len(W), 'nicht erkannt', len(miss), 'Dauer', round(len(a) / sr, 2))

#!/usr/bin/env python3
"""Stimme über ElevenLabs (API-Key wird vom Netzwerk-Proxy eingefügt, nie im Code).
Aufruf: python3 tools/eleven.py <script.json> <ausgabe-ordner>
script.json: {"voice":"<voice_id>","model":"eleven_multilingual_v2"|"eleven_v3","tempo":1.0,
              "settings":{...},"parts":["Satz 1","Satz 2",...],"gap":0.0}
Ausgabe: voice.wav (48 kHz), words.json [[wort,start,ende],…], parts.json [start je Satz], dur"""
import json, os, sys, base64, subprocess, urllib.request, re

sc = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
text = " ".join(sc["parts"])
body = {"text": text, "model_id": sc.get("model", "eleven_multilingual_v2")}
if sc.get("settings"): body["voice_settings"] = sc["settings"]
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{sc['voice']}/with-timestamps?output_format=mp3_44100_128",
    data=json.dumps(body).encode(), headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
r = json.load(urllib.request.urlopen(req, timeout=300))
mp3 = os.path.join(out, "raw.mp3"); open(mp3, "wb").write(base64.b64decode(r["audio_base64"]))
al = r.get("normalized_alignment") or r["alignment"]
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
tempo = float(sc.get("tempo", 1.0))
af = f"rubberband=tempo={tempo}:pitch=1," if tempo != 1.0 else ""
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-af", af + "aresample=48000", "-ac", "1", os.path.join(out, "voice.wav")], check=True)
# Wörter aus Zeichen zusammensetzen (Audio-Tags wie [angry] überspringen)
words, cur, cs, ce, tag = [], "", None, None, False
for c, a, b in zip(chars, st, en):
    if c == "[": tag = True
    if tag:
        if c == "]": tag = False
        continue
    if c.isspace():
        if cur: words.append([cur, cs / tempo, ce / tempo]); cur = ""
        continue
    if not cur: cs = a
    cur += c; ce = b
if cur: words.append([cur, cs / tempo, ce / tempo])
words = [[w, round(a, 3), round(b, 3)] for w, a, b in words if re.search(r"[A-Za-z0-9]", w)]
# Satzanfänge: Wortanzahl je Teil ohne Tags
starts, i = [], 0
for p in sc["parts"]:
    n = len([w for w in re.sub(r"\[[^\]]*\]", " ", p).split() if re.search(r"[A-Za-z0-9]", w)])
    starts.append(words[i][1] if i < len(words) else words[-1][2]); i += n
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(out, "voice.wav")], capture_output=True, text=True).stdout)
json.dump(words, open(os.path.join(out, "words.json"), "w")); json.dump({"parts": [round(s, 3) for s in starts], "dur": round(dur, 3)}, open(os.path.join(out, "parts.json"), "w"))
print("Wörter:", len(words), "Dauer:", round(dur, 2), "Satzanfänge:", [round(s, 2) for s in starts])

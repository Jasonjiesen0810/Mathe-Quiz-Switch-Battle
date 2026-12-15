#!/usr/bin/env python3
"""Baut ein Zwei-Teil-Video: (1) echtes/realistisches Filmmaterial + transparentes Overlay, Lehrer-Stimme, KEINE Musik
→ (2) HTML-Motivationsteil mit lauter Stimme + Musik.
Aufruf: python3 tools/assemble_split.py <config.json>"""
import json, subprocess, sys, os, shutil, wave
import numpy as np
cfg = json.load(open(sys.argv[1])); N = cfg["nr"]; NAME = cfg["name"]; W = f"drafts/{N}_vo/build"; os.makedirs(W, exist_ok=True)
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
def sh(*a, **k): subprocess.run(list(a), check=True, **k)
D1, D2, FPS = cfg["part1_dur"], cfg["part2_dur"], 30
# 1) Filmmaterial → 1080x1920/30fps
if cfg.get("part1_html"): pass
elif cfg.get("base_video"): shutil.copy(cfg["base_video"], f"{W}/base1.mp4") if os.path.abspath(cfg["base_video"]) != os.path.abspath(f"{W}/base1.mp4") else None
else: sh("ffmpeg", "-loglevel", "error", "-y", "-framerate", str(cfg["frames_fps"]), "-i", cfg["frames"], "-vf", f"scale=1080:1920:flags=lanczos,fps={FPS},format=yuv420p", "-t", str(D1), "-c:v", "libx264", "-crf", "14", "-preset", "medium", f"{W}/base1.mp4")
# 2) Overlay (transparent) + 3) Motivationsteil
if cfg.get("part1_html"):  # Präsentation: komplettes Teil-1-HTML (Bildfolge + Folien)
    sh("node", "tools/export.js", cfg["part1_html"], f"{W}/part1.mp4", str(FPS), env=env)
else:
    sh("node", "tools/export.js", cfg["overlay_html"], f"{W}/ov.mov", str(FPS), env=dict(env, ALPHA="1"))
    sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{W}/base1.mp4", "-i", f"{W}/ov.mov", "-filter_complex", "[0][1]overlay=format=auto,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-t", str(D1), f"{W}/part1.mp4")
sh("node", "tools/export.js", cfg["part2_html"], f"{W}/part2.mp4", str(FPS), env=env)
sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{W}/part1.mp4", "-i", f"{W}/part2.mp4", "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", f"{W}/video.mp4")
# 4) Ton: Stimmen + SFX (Teil 1 ohne Musik)
TOT = D1 + D2; SR = 48000
def load(p):
    sh("ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ac", "1", "-ar", str(SR), f"{W}/tmp.wav")
    with wave.open(f"{W}/tmp.wav") as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
track = np.zeros(int(TOT * SR) + SR, np.float32)
def put(a, at, g=1.0):
    i = int(at * SR); j = min(len(track), i + len(a)); track[i:j] += a[:j - i] * g
# Stimmen mit eigener Klangkette
sh("ffmpeg", "-loglevel", "error", "-y", "-i", cfg["voice1"], "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=150,loudnorm=I=-17:TP=-2", "-ar", str(SR), f"{W}/v1.wav")
sh("ffmpeg", "-loglevel", "error", "-y", "-i", cfg["voice2"], "-af", "highpass=f=80,acompressor=threshold=-22dB:ratio=4:attack=3:release=90,loudnorm=I=-13:TP=-1.5", "-ar", str(SR), f"{W}/v2.wav")
put(load(f"{W}/v1.wav"), cfg["voice1_at"]); put(load(f"{W}/v2.wav"), D1 + cfg["voice2_at"])
if cfg.get("bed1"): put(load(cfg["bed1"]), 0, cfg.get("bed1_gain", 1.0))  # eigene Klangspur Teil 1 (z. B. Satisfying-Töne)
# SFX: Teil 1 manuell, Teil 2 automatisch aus dem HTML
GAIN = {"whoosh": .45, "impact": .7, "thud": .5, "brick": .55, "pop": .32, "tick": .3, "ding": .35, "shimmer": .3, "riser": .4, "clang": .45, "swish": .45, "glass": .5, "shutter": .45, "scratch": .4, "heartbeat": .6, "clap": .45, "alarm": .35, "switch": .5}
ev = [dict(n=n, at=a, v=v) for a, n, v in cfg.get("sfx1", [])]
out = subprocess.run(["node", "tools/sfxlist.js", cfg["part2_html"]], capture_output=True, text=True, env=env).stdout
ev += [dict(e, at=e["at"] + D1) for e in json.loads(out)]
for e in ev:
    a = load(f"materials/sfx/{e['n']}.wav"); at = e["at"] - (len(a) / SR if e["n"] == "riser" else 0)
    put(a, max(0, at), GAIN.get(e["n"], .4) * e.get("v", 1))
track = track[:int(TOT * SR)]; track /= max(1.0, np.abs(track).max() / .97)
with wave.open(f"{W}/voice_sfx.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((track * 32767).astype(np.int16).tobytes())
up = f"output/{N}_{NAME}_UPLOAD_ohne-musik.mp4"; pv = f"output/{N}_{NAME}_VORSCHAU_musik.mp4"
sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{W}/video.mp4", "-i", f"{W}/voice_sfx.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", up)
# 5) Vorschau: Musik erst ab dem Motivationsteil, unter der Stimme geduckt
ms = D1 + cfg["music_from"]; md = TOT - ms
sh("ffmpeg", "-loglevel", "error", "-y", "-ss", str(cfg["music_offset"]), "-t", str(md), "-i", f"materials/musik/{cfg['music']}", "-i", f"{W}/voice_sfx.wav",
   "-filter_complex", f"[0]aresample={SR},volume={cfg['music_vol']},afade=t=in:st=0:d=0.15,afade=t=out:st={md-1.5}:d=1.5,adelay={int(ms*1000)}|{int(ms*1000)}[m];[1]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=350[md];[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I=-13:TP=-1.2[o]",
   "-map", "[o]", "-ar", str(SR), f"{W}/mix.wav")
sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{W}/video.mp4", "-i", f"{W}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", pv)
print("fertig", N, up, pv)

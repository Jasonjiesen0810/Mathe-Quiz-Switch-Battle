#!/usr/bin/env python3
"""Kurzvideo NUR mit Motivationsteil (kein Satisfying-Intro): roast.js-Szenen + Stimme + eigene Musik.
Aufruf: python3 tools/build_solo.py 58"""
import json, os, sys, subprocess
I = lambda **k: k
V = {
58: dict(name="lili-kopf-hoch", lang="de", mot="el_mot", hair=1, bpm=72,
  red=["schwer", "kommentare"], serif=["lili", "freundin", "braucht", "gym", "stärke", "allein"], scenes=[
  I(s=0, type="figure", pose="droop"), I(s=0, type="icons", items=[["cloud", 7, "SCHWER"]]),
  I(s=1, type="figure", pose="droop"), I(s=1, type="icons", items=[["chat", 3, "KOMMENTARE"]]),
  I(s=2, type="figure", pose="stand"), I(s=2, type="icons", items=[["heart", 5, "GUTE FREUNDIN"], ["people", 11, "IMMER DA"]]),
  I(s=3, type="figure", pose="stand"), I(s=3, type="icons", items=[["dumbbell", 2, "GYM"], ["arrow", 8, "STÄRKE"]]),
  I(s=4, type="figure", pose="walk")]),
}
n = int(sys.argv[1]); v = V[n]; d = f"drafts/{n}_vo"; md = f"{d}/{v['mot']}"; W = f"{d}/build"; os.makedirs(W, exist_ok=True)
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
sh = lambda *a, **k: subprocess.run(list(a), check=True, **k)
mw = json.load(open(f"{md}/words.json")); mp = json.load(open(f"{md}/parts.json"))
MP = [min(mw, key=lambda w: abs(w[1] - x))[1] for x in mp["parts"]]; MP[0] = 0.0
LEAD = .4  # kurzer Atemzug, bevor die Stimme einsetzt
mw = [[w, round(a + LEAD, 3), round(b + LEAD, 3)] for w, a, b in mw]; MP = [0.0] + [m + LEAD for m in MP[1:]]
open(f"{d}/mot_words.js", "w").write("window.WORDS=" + json.dumps(mw, ensure_ascii=False) + ";window.MP=" + json.dumps(MP) + ";")
D = round(mp["dur"] + LEAD + .9, 2)
spec = dict(dur=D, seed=600 + n, card=None, calm=1, bold=1, red=v["red"], serif=v["serif"], shout=[], scenes=v["scenes"], sfx=[], hair=v.get("hair", 0))
html = f"drafts/{n}_{v['name']}.html"
open(html, "w").write(f'<!doctype html><html lang="{v.get("lang","en")}"><head><meta charset="utf-8"><title>{n} {v["name"]}</title></head><body>\n<script src="{n}_vo/mot_words.js"></script>\n<script>window.SPEC={json.dumps(spec, ensure_ascii=False)};</script>\n<script src="lib/roast.js"></script>\n<script src="lib/core.js"></script>\n</body></html>\n')
sh("python3", "tools/soft_music.py", f"{d}/music.wav", str(D), str(v.get("bpm", 72)))
sh("node", "tools/export.js", html, f"{W}/video.mp4", "30", env=env)
sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{md}/voice.wav", "-af", f"highpass=f=80,acompressor=threshold=-22dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5,adelay={int(LEAD*1000)}|{int(LEAD*1000)}", "-ar", "48000", "-ac", "2", f"{W}/voice.wav")
up = f"output/{n}_{v['name']}_UPLOAD.mp4"
sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{W}/video.mp4", "-i", f"{W}/voice.wav", "-i", f"{d}/music.wav", "-filter_complex",
   "[2]volume=0.55[m];[1][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]", "-map", "0:v", "-map", "[a]", "-t", str(D),
   "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", up)
sh("ffmpeg", "-loglevel", "error", "-y", "-i", f"{W}/video.mp4", "-i", f"{W}/voice.wav", "-map", "0:v", "-map", "1:a", "-t", str(D), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", f"output/{n}_{v['name']}_UPLOAD_ohne-musik.mp4")
print("fertig", n, D, "s", up)

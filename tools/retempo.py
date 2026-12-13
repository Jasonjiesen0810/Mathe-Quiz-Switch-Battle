#!/usr/bin/env python3
"""Tempo einer Stimme ändern (Tonhöhe bleibt) und Zeitstempel mitskalieren: retempo.py <ordner> <faktor>"""
import sys, json, subprocess, os
d, T = sys.argv[1], float(sys.argv[2])
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{d}/voice.wav", "-af", f"rubberband=tempo={T}:pitch=1", "-ar", "48000", f"{d}/v_t.wav"], check=True)
os.replace(f"{d}/v_t.wav", f"{d}/voice.wav")
w = json.load(open(f"{d}/words.json")); json.dump([[a, round(b / T, 3), round(c / T, 3)] for a, b, c in w], open(f"{d}/words.json", "w"))
p = json.load(open(f"{d}/parts.json")); p = {"parts": [round(x / T, 3) for x in p["parts"]], "dur": round(p["dur"] / T, 3)}; json.dump(p, open(f"{d}/parts.json", "w")); print(d, p)

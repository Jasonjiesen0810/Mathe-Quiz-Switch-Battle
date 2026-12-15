"""'What are you doing?!'-Videos: Teil 1 = Satisfying-Simulation + Pause + "Bro. What are you doing?", Teil 2 = Motivation (roast.js).
Teil 1: eigene ruhige Klangspur aus der Simulation (tools/sat_audio.py), KEINE Musik. Musik (Eye of Ra) erst ab dem Motivationsteil, startet direkt mit dem Drop (Song 53,0 s).
Aufruf: python3 tools/build_sat.py 52 [53 …]  (nur Videos, deren Stimme NN_vo/el_mot existiert)"""
import json,os,sys,wave,shutil,subprocess
I=lambda **k:k
TP=9.0; DROP=53.0
V={
52:dict(sim="lines",seed=28,v=380,hook="WHO WILL WIN?",name="bouncing-lines",red=["bounce.","wall."],serif=["build","lines.","potential."],scenes=[
  I(s=0,type="figure",pose="phone"),I(s=0,type="icons",items=[["book",4,"SKILL"],["ball",10,"BALLS"]]),
  I(s=1,type="figure",pose="phone"),I(s=1,type="icons",items=[["hammer",4,"BUILD"],["eye",8,"WATCH"]]),
  I(s=2,type="figure",pose="droop"),I(s=2,type="pills",items=[["YOUR LIFE",8],["THEIR LINES",14,"hot"]]),
  I(s=3,type="figure",pose="stand"),I(s=3,type="icons",items=[["brick",4,"BRICK"],["page",12,"PAGE"]]),
  I(s=4,type="figure",pose="phone"),I(s=4,type="icons",items=[["window",4,"WINDOW"],["wall",7,"WALL"]]),
  I(s=5,type="figure",pose="droop"),
  I(s=6,type="figure",pose="stand"),I(s=6,type="pills",items=[["YOUR POTENTIAL",3,"hot"]])],mot="el_mot2"),
}
bro=json.load(open("materials/voice/bro/bro_fast_words.json"));BL=bro[-1][2]
for n in map(int,sys.argv[1:]):
  v=V[n];d=f"drafts/{n}_vo";os.makedirs(d,exist_ok=True)
  vs=.03;D1=round(TP+vs+BL+.05,2)
  open(f"{d}/pw.js","w").write("window.PW="+json.dumps([[w,round(a+vs,3),round(b+vs,3)] for w,a,b in bro])+";")
  open(f"drafts/{n}a_satisfy.html","w").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{n} satisfying</title></head><body>\n<script src="{n}_vo/pw.js"></script>\n<script>window.SAT={json.dumps(dict(sim=v["sim"],hook=v["hook"],tp=TP,dur=D1,seed=v.get("seed",n*7),v=v.get("v")))};</script>\n<script src="../tools/sim_lines.js"></script>\n<script src="lib/satisfy.js"></script>\n</body></html>\n')
  md=f"{d}/{v.get('mot','el_mot')}";mw=json.load(open(f"{md}/words.json"));mp=json.load(open(f"{md}/parts.json"))
  MP=[min(mw,key=lambda w:abs(w[1]-x))[1] for x in mp["parts"]];MP[0]=0.0
  open(f"{d}/mot_words.js","w").write("window.WORDS="+json.dumps(mw)+";window.MP="+json.dumps(MP)+";")
  D2=round(mp["dur"]+.8,2)
  spec=dict(dur=D2,seed=600+n,card=None,calm=1,red=v["red"],serif=v["serif"],shout=[],scenes=v["scenes"],sfx=[])
  open(f"drafts/{n}b_motivation.html","w").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{n} motivation</title></head><body>\n<script src="{n}_vo/mot_words.js"></script>\n<script>window.SPEC={json.dumps(spec,ensure_ascii=False)};</script>\n<script src="lib/roast.js"></script>\n<script src="lib/core.js"></script>\n</body></html>\n')
  shutil.copy("materials/voice/bro/bro_fast.wav",f"{d}/bro.wav")
  cfg=dict(nr=n,name=v["name"],part1_html=f"drafts/{n}a_satisfy.html",part2_html=f"drafts/{n}b_motivation.html",part1_dur=D1,part2_dur=D2,
    voice1=f"{d}/bro.wav",voice1_at=TP+vs,voice2=f"{md}/voice.wav",voice2_at=0.0,
    sfx1=[[TP,"scratch",0.7],[TP,"impact",0.6]],music="s14_eye_of_ra.mp3",music_offset=DROP-.05,music_vol=0.5,music_from=0.0,bed1=f"{d}/bed.wav",bed1_gain=.9)
  subprocess.run(["node","tools/sat_events.js",f"drafts/{n}a_satisfy.html",f"{d}/events.json"],check=True,env=dict(os.environ,NODE_PATH=subprocess.run(["npm","root","-g"],capture_output=True,text=True).stdout.strip()))
  subprocess.run(["python3","tools/sat_audio.py",f"{d}/events.json",str(TP),str(D1),f"{d}/bed.wav"],check=True)
  json.dump(cfg,open(f"{d}/assemble.json","w"),indent=1);print(n,"Teil1",D1,"Teil2",D2,"Musik ab",cfg["music_offset"])

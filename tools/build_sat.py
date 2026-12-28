"""'What are you doing?!'-Videos: Teil 1 = Satisfying-Simulation + Pause + "Bro. What are you doing?", Teil 2 = Motivation (roast.js).
Teil 1: eigene ruhige Klangspur aus der Simulation (tools/sat_audio.py), KEINE Musik. Musik (Eye of Ra) erst ab dem Motivationsteil, startet direkt mit dem Drop (Song 53,0 s).
Aufruf: python3 tools/build_sat.py 52 [53 …]  (nur Videos, deren Stimme NN_vo/el_mot existiert)"""
import json,os,sys,wave,shutil,subprocess
I=lambda **k:k
DROP=53.0
V={
52:dict(sim="lines",seed=28,v=380,hook="WHO WILL WIN?",name="bouncing-lines",red=["bounce.","wall."],serif=["build","lines.","potential."],scenes=[
  I(s=0,type="figure",pose="phone"),I(s=0,type="icons",items=[["book",4,"SKILL"],["ball",10,"BALLS"]]),
  I(s=1,type="figure",pose="phone"),I(s=1,type="icons",items=[["hammer",4,"BUILD"],["eye",8,"WATCH"]]),
  I(s=2,type="figure",pose="droop"),I(s=2,type="pills",items=[["YOUR LIFE",8],["THEIR LINES",14,"hot"]]),
  I(s=3,type="figure",pose="stand"),I(s=3,type="icons",items=[["brick",4,"BRICK"],["page",12,"PAGE"]]),
  I(s=4,type="figure",pose="phone"),I(s=4,type="icons",items=[["window",4,"WINDOW"],["wall",7,"WALL"]]),
  I(s=5,type="figure",pose="droop"),
  I(s=6,type="figure",pose="stand"),I(s=6,type="pills",items=[["YOUR POTENTIAL",3,"hot"]])],mot="el_mot2"),
53:dict(sim="rings",seed=1459,v=500,gap=1.4,tp=9.85,hook="WILL IT ESCAPE?",name="ring-escape",bold=1,
  red=["stuck","instead.","semester.","smaller."],serif=["moving.","study.","train.","started.","opened.","you?","inside."],scenes=[
  I(s=0,type="figure",pose="stand"),I(s=0,type="icons",items=[["ring",2,"BROKE OUT"],["arrow",16,"KEPT MOVING"]]),
  I(s=1,type="figure",pose="phone"),I(s=1,type="icons",items=[["loop",4,"STILL STUCK"]]),
  I(s=2,type="figure",pose="phone"),I(s=2,type="icons",items=[["phone",5,"SCROLL"],["pad",15,"ONE MORE ROUND"]]),
  I(s=3,type="figure",pose="droop"),I(s=3,type="cards",items=[["EPISODE","ALL NIGHT",5],["NIGHT","SEMESTER",11],["CIRCLE","SMALLER",18,"dark"]]),
  I(s=4,type="figure",pose="phone"),I(s=4,type="icons",items=[["think",4,"YOU"],["run",6,"HIM"],["wall",15,"IT OPENED"]]),
  I(s=5,type="figure",pose="stand"),I(s=5,type="icons",items=[["arrow",9,"KEEP MOVING"]]),
  I(s=6,type="figure",pose="walk")]),
54:dict(sim="pend",seed=54,tp=7.8,hook="WAIT FOR IT...",name="wait-for-it",bold=1,cut="black",
  red=["year.","ashamed."],serif=["longer.","someone.","again.","waiting.","proof.","forever."],scenes=[
  I(s=0,type="figure",pose="phone"),I(s=0,type="icons",items=[["clock",3,"10 SECONDS"],["kid",9,"YOUNGER YOU"]]),
  I(s=1,type="figure",pose="droop"),I(s=1,type="icons",items=[["kid",3,"THE KID"],["trophy",13,"HIS PLANS"]]),
  I(s=2,type="figure",pose="phone"),I(s=2,type="icons",items=[["bed",6,"WAKE UP"],["phone",7,"SCROLL"],["cal",9,"TOMORROW"]]),
  I(s=3,type="figure",pose="droop"),I(s=3,type="cards",items=[["1 DAY","A WEEK",5,"dark"],["1 WEEK","A YEAR",10],["HIM","WAITING",16,"dark"]]),
  I(s=4,type="figure",pose="droop"),I(s=4,type="pills",items=[["NOT ANGRY",9,"strike"],["ASHAMED",12,"hot"]]),
  I(s=5,type="figure",pose="stand"),I(s=5,type="icons",items=[["page",8,"PAGE"],["run",10,"WORKOUT"],["arrow",13,"REAL TRY"]]),
  I(s=6,type="figure",pose="walk")]),
55:dict(sim="grow",seed=55,gr=1.12,tp=8.82,hook="WILL IT FILL IT?",name="will-it-fill",bold=1,
  red=["excuses.","behind.","tried."],serif=["bigger.","now.","comfortable.","almost."],scenes=[
  I(s=0,type="figure",pose="stand"),I(s=0,type="icons",items=[["seed",7,"SMALL HITS"]]),
  I(s=1,type="figure",pose="phone"),I(s=1,type="icons",items=[["cal3",5,"3 YEARS"],["bed",9,"SAME ROOM"],["phone",11,"SAME PHONE"]]),
  I(s=2,type="figure",pose="phone"),I(s=2,type="cards",items=[["NIGHT","LAZY",8,"dark"],["WORKOUT","SKIPPED",11],["FEELING","COMFY",15,"dark"]]),
  I(s=3,type="figure",pose="droop"),I(s=3,type="bars",title="BIGGEST REGRETS",src="Gilovich & Medvec, Cornell (1995)",items=[["DID",.3,14,0],["NEVER TRIED",.95,21,1]]),
  I(s=4,type="figure",pose="stand"),I(s=4,type="icons",items=[["page",8,"PAGE"],["run",10,"WORKOUT"],["meal",13,"REAL MEAL"]]),
  I(s=5,type="figure",pose="stand"),I(s=5,type="icons",items=[["clock",3,"TIME"],["mirror",9,"WHO?"]]),
  I(s=6,type="figure",pose="walk")]),
56:dict(sim="melody",song="elise",v=560,tp=8.36,hook="GUESS THE SONG",name="melody-ball",bold=1,cut="black",
  red=["raining","repeat"],serif=["hearing","anyway","tired","life","time","see","song"],scenes=[
  I(s=0,type="figure",pose="stand"),I(s=0,type="icons",items=[["note",6,"3 NOTES"],["ear",15,"GOING DEAF"]]),
  I(s=1,type="figure",pose="stand"),I(s=1,type="icons",items=[["pen",11,"KEPT WRITING"]]),
  I(s=2,type="figure",pose="phone"),I(s=2,type="icons",items=[["page",6,"ONE PAGE"],["bed",9,"TIRED"],["cloud",16,"RAINING"]]),
  I(s=3,type="figure",pose="droop"),I(s=3,type="cards",items=[["EXCUSE","HABIT",4],["HABIT","LIFE",10],["SONG","ON REPEAT",15,"dark"]]),
  I(s=4,type="figure",pose="stand"),I(s=4,type="icons",items=[["page",12,"PAGE"],["run",14,"WORKOUT"],["arrow",17,"HONEST DAY"]]),
  I(s=5,type="figure",pose="stand"),I(s=5,type="pills",items=[["HE COULDN'T HEAR",6],["YOU CAN SEE",16,"hot"]]),
  I(s=6,type="figure",pose="walk")]),
57:dict(sim="grow",seed=57,gr=1.12,tp=8.82,hook="WIRD ER ES FÜLLEN?",name="lili-hater",bold=1,hair=1,inter="el_inter",mot="el_mot",
  red=["kleiner","falsch","zweifel","bildschirm"],serif=["größer","lili","aufprall","gym","training","erfolg","profilbild","rolle","widerstand","stärker"],scenes=[
  I(s=0,type="figure",pose="stand"),I(s=0,type="icons",items=[["arrow",4,"GRÖSSER"]]),
  I(s=1,type="figure",pose="stand"),I(s=1,type="icons",items=[["chat",9,"HATE"]]),
  I(s=2,type="figure",pose="stand"),I(s=2,type="icons",items=[["dumbbell",3,"GYM"],["bed",7,"SIE SCHLAFEN"],["phone",15,"KOMMENTAR"]]),
  I(s=3,type="figure",pose="stand"),I(s=3,type="icons",items=[["noface",4,"WER?"]],x=760,y=700,scale=1),I(s=3,type="pills",items=[["KEIN ZIEL",13],["KEIN ERFOLG",15],["KEIN BILD",17,"hot"]],x=760,y=1000),
  I(s=4,type="figure",pose="droop"),I(s=4,type="cards",items=[["KOMMENTAR","ZWEIFEL",4,"dark"],["ZWEIFEL","KEIN GYM",10],["FREMDE","DEIN LEBEN",17,"dark"]]),
  I(s=5,type="figure",pose="stand"),I(s=5,type="icons",items=[["dumbbell",5,"WIDERSTAND"],["arrow",16,"STÄRKER"]]),
  I(s=6,type="figure",pose="stand"),I(s=6,type="icons",items=[["people",6,"NEBEN DIR"],["phone",12,"BILDSCHIRM"]]),
  I(s=7,type="figure",pose="walk")]),
}
bro=json.load(open("materials/voice/bro/bro_fast_words.json"))
for n in map(int,sys.argv[1:]):
  v=V[n];d=f"drafts/{n}_vo";os.makedirs(d,exist_ok=True);TP=v.get("tp",9.0);CUT=v.get("cut","pause")
  vs=.65 if CUT=="black" else .03   # schwarzer Schnitt: kurz Stille, dann der Satz
  iw=f"{d}/{v.get('inter','kb_inter')}"
  if os.path.exists(f"{iw}/words.json"):PWs=json.load(open(f"{iw}/words.json"));IWAV=f"{iw}/voice.wav"
  else:PWs=bro;IWAV="materials/voice/bro/bro_fast.wav"
  BL=PWs[-1][2];D1=round(TP+vs+BL+(.35 if CUT=="black" else .05),2)
  open(f"{d}/pw.js","w").write("window.PW="+json.dumps([[w,round(a+vs,3),round(b+vs,3)] for w,a,b in PWs])+";")
  open(f"drafts/{n}a_satisfy.html","w").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{n} satisfying</title></head><body>\n<script src="{n}_vo/pw.js"></script>\n<script>window.SAT={json.dumps(dict(sim=v["sim"],hook=v["hook"],tp=TP,dur=D1,seed=v.get("seed",n*7),v=v.get("v"),gap=v.get("gap"),gr=v.get("gr"),song=v.get("song"),cut=CUT))};</script>\n<script src="../tools/sim_{v["sim"] if v["sim"] in ("rings","melody") else "lines"}.js"></script>\n<script src="lib/satisfy.js"></script>\n</body></html>\n')
  shutil.copy(IWAV,f"{d}/bro.wav")
  subprocess.run(["node","tools/sat_events.js",f"drafts/{n}a_satisfy.html",f"{d}/events.json"],check=True,env=dict(os.environ,NODE_PATH=subprocess.run(["npm","root","-g"],capture_output=True,text=True).stdout.strip()))
  subprocess.run(["python3","tools/sat_audio.py",f"{d}/events.json",str(TP),str(D1),f"{d}/bed.wav",CUT],check=True)
  md=f"{d}/{v.get('mot','kb_mot')}"
  if not os.path.exists(f"{md}/words.json"):print(n,"Teil1",D1,"– Motivationsstimme fehlt noch");continue
  mw=json.load(open(f"{md}/words.json"));mp=json.load(open(f"{md}/parts.json"))
  MP=[min(mw,key=lambda w:abs(w[1]-x))[1] for x in mp["parts"]];MP[0]=0.0
  open(f"{d}/mot_words.js","w").write("window.WORDS="+json.dumps(mw)+";window.MP="+json.dumps(MP)+";")
  D2=round(mp["dur"]+.8,2)
  spec=dict(dur=D2,seed=600+n,card=None,calm=1,bold=v.get("bold",0),red=v["red"],serif=v["serif"],shout=[],scenes=v["scenes"],sfx=[],hair=v.get("hair",0))
  open(f"drafts/{n}b_motivation.html","w").write(f'<!doctype html><html lang="{"de" if n==57 else "en"}"><head><meta charset="utf-8"><title>{n} motivation</title></head><body>\n<script src="{n}_vo/mot_words.js"></script>\n<script>window.SPEC={json.dumps(spec,ensure_ascii=False)};</script>\n<script src="lib/roast.js"></script>\n<script src="lib/core.js"></script>\n</body></html>\n')
  cfg=dict(nr=n,name=v["name"],part1_html=f"drafts/{n}a_satisfy.html",part2_html=f"drafts/{n}b_motivation.html",part1_dur=D1,part2_dur=D2,
    voice1=f"{d}/bro.wav",voice1_at=TP+vs,voice2=f"{md}/voice.wav",voice2_at=0.0,
    sfx1=[] if CUT=="black" else [[TP,"scratch",0.7],[TP,"impact",0.6]],music="s14_eye_of_ra.mp3",music_offset=DROP-.05,music_vol=0.5,music_from=0.0,bed1=f"{d}/bed.wav",bed1_gain=.9)
  json.dump(cfg,open(f"{d}/assemble.json","w"),indent=1);print(n,"Teil1",D1,"Teil2",D2,"Musik ab",cfg["music_offset"])

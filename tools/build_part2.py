"""Teil 2: Harrys ruhige Wiederholung (Echo) direkt ab 0.0 s + ruhiger Roast. Schreibt part2_voice3.wav, mot3_words.js, NNb_motivation2.html."""
import json,wave,numpy as np
def rd(p):
  w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32),w.getframerate()
def wr(p,a,sr):
  w=wave.open(p,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(np.clip(a,-32767,32767).astype(np.int16).tobytes())
I=lambda **k:k
# Echo: Gruppen (Wortindizes im Wiederholungssatz); oben = wiederholter Lehrersatz (Serif), unten = neue Bedeutung (fett)
ECHO={48:[I(from_=0,to=7,serif=1,top=560),I(from_=7,to=15,top=1130)],
      49:[I(from_=0,to=2,serif=1,top=640),I(from_=2,to=9,top=1050)],
      50:[I(from_=0,to=7,serif=1,top=520),I(from_=7,to=12,top=1160)],
      51:[I(from_=0,to=4,serif=1,top=600),I(from_=4,to=7,top=1050)]}
SC={
48:dict(red=["nothing"],serif=["small","push","pushes"],scenes=[
  I(s=1,type="figure",pose="stand"),I(s=1,type="pills",items=[["THE BODY",6],["THE BUSINESS",8],["THE MONEY",10]]),
  I(s=2,type="figure",pose="droop"),I(s=2,type="big",text="10 min",j=1,size=200),
  I(s=3,type="pills",items=[["ONE PAGE",1,"strike"],["ONE WORKOUT",5,"strike"],["ONE CALL",9,"strike"]]),
  I(s=4,type="figure",pose="phone"),I(s=4,type="big",text="0",j=3,size=300),
  I(s=5,type="figure",pose="angry"),I(s=6,type="figure",pose="point"),I(s=6,type="pills",items=[["TODAY",2,"hot"],["NEXT",6]]),
  I(s=7,type="figure",pose="walk"),I(s=7,type="final",label="SAVE THIS")]),
49:dict(red=["nothing"],serif=["thirty","three"],scenes=[
  I(s=1,type="figure",pose="stand"),I(s=1,type="pills",items=[["GYM: 2 WEEKS",1],["BUSINESS: 1 MONTH",5],["BOOK: CHAPTER 1",10]]),
  I(s=2,type="figure",pose="droop"),I(s=2,type="big",text="×2 ×2 ×2",j=1,size=150),
  I(s=3,type="figure",pose="point"),I(s=4,type="big",text="30",j=10,size=300),
  I(s=5,type="figure",pose="angry"),I(s=6,type="figure",pose="stand"),I(s=6,type="pills",items=[["1 THING",2],["90 DAYS",4,"hot"],["NO QUITTING AT 3",6]]),
  I(s=7,type="figure",pose="walk"),I(s=7,type="final",label="SAVE THIS")]),
50:dict(red=["nothing"],serif=["roots","growth."],scenes=[
  I(s=1,type="figure",pose="phone"),I(s=1,type="pills",items=[["MIRROR",6],["VIEWS",13],["ACCOUNT",22]]),
  I(s=2,type="figure",pose="droop"),I(s=3,type="big",text="91 cm",j=2,size=200),
  I(s=4,type="figure",pose="angry"),I(s=4,type="pills",items=[["ROOTS",5,"hot"],["GROWTH",7]]),
  I(s=5,type="figure",pose="point"),I(s=5,type="pills",items=[["SAME TIME",4],["EVERY DAY",6],["ESPECIALLY NOW",8,"hot"]]),
  I(s=6,type="figure",pose="walk"),I(s=6,type="final",label="SAVE THIS")]),
51:dict(red=["run.","comfortable"],serif=["diamond.","pressure.","something.","stay."],scenes=[
  I(s=1,type="figure",pose="droop"),I(s=1,type="pills",items=[["THE EXAM",1],["THE DEADLINE",6],["THE WORKOUT",8]]),
  I(s=2,type="figure",pose="stand"),
  I(s=3,type="figure",pose="point"),I(s=3,type="big",text="PRESSURE",j=2,size=140,x=540,y=1620),
  I(s=4,type="figure",pose="run"),I(s=4,type="pills",items=[["PHONE",11,"strike"],["BED",15,"strike"]]),
  I(s=5,type="figure",pose="droop"),I(s=5,type="big",text="COMFORT",j=1,size=150,x=540,y=1620),
  I(s=6,type="figure",pose="angry"),I(s=6,type="pills",items=[["ONE MORE PAGE",6],["ONE MORE REP",9],["ONE MORE HOUR",12,"hot"]]),
  I(s=7,type="figure",pose="walk"),
  I(s=8,type="final",label="SAVE THIS")]),
}
MOT={51:"el_mot4"}  # Video 51: emotionalerer Text (Feedback 15.12.)
for n in [48,49,50,51]:
  d=f"drafts/{n}_vo"
  iv,sr=rd(f"{d}/el_int3/voice.wav");iw=json.load(open(f"{d}/el_int3/words.json"))
  md=f"{d}/{MOT.get(n,'el_mot3')}";mv,sr2=rd(f"{md}/voice.wav");mw=json.load(open(f"{md}/words.json"));mp=json.load(open(f"{md}/parts.json"))["parts"]
  assert sr==sr2
  win=int(sr*.01);e=np.sqrt(np.convolve(iv**2,np.ones(win)/win,"same"));on=np.argmax(e>0.03*e.max())/sr  # echter Sprechbeginn (Zeitstempel sind ungenau!)
  cut=max(0,on-.04);iv=iv[int(cut*sr):];iw=[[w,round(max(0,a-cut),3),round(b-cut,3)] for w,a,b in iw];iw[0][1]=0.03
  ilen=iw[-1][2]+.85
  ms=[min(mw,key=lambda w:abs(w[1]-x))[1] for x in mp]
  T=ilen+len(mv)/sr+.6
  a=np.zeros(int(T*sr)+1,np.float32);a[:len(iv)]+=iv;i=int(ilen*sr);a[i:i+len(mv)]+=mv
  wr(f"{d}/part2_voice3.wav",a,sr)
  W=iw+[[w,round(x+ilen,3),round(y+ilen,3)] for w,x,y in mw]
  MP=[0.0]+[round(ilen+x,3) for x in ms]
  open(f"{d}/mot3_words.js","w").write("window.WORDS="+json.dumps(W)+";window.MP="+json.dumps(MP)+";")
  sc=SC[n];k=next(i for i,w in enumerate(iw) if w[0].endswith("..."))+1
  eg=[dict(serif=1,top=ECHO[n][0]["top"],**{"from":0,"to":k}),dict(top=ECHO[n][1]["top"],**{"from":k,"to":len(iw)})]
  spec=dict(dur=round(T,2),seed=500+n,card=None,calm=1,echo=dict(n=len(iw),groups=eg),
            red=sc["red"],serif=sc["serif"],shout=[],scenes=sc["scenes"],sfx=[[0.0,"impact",0.35]])
  open(f"drafts/{n}b_motivation2.html","w").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{n} motivation</title></head><body>\n<script src="{n}_vo/mot3_words.js"></script>\n<script>window.SPEC={json.dumps(spec,ensure_ascii=False)};</script>\n<script src="lib/roast.js"></script>\n<script src="lib/core.js"></script>\n</body></html>\n')
  print(n,"part2",spec["dur"],"echo",len(iw),"MP",MP)

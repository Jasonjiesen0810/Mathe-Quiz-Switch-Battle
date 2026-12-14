"""Baut Teil 1 (schlichte Präsentation): Lehrerstimme (unverändertes Tempo) + Brückensatz, Folien-Seiten NNa_presentation2.html."""
import json,wave,numpy as np
def rd(p):
  w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32),w.getframerate()
def wr(p,a,sr):
  w=wave.open(p,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(np.clip(a,-32767,32767).astype(np.int16).tobytes())
I=lambda **k:k
SL={
48:[I(s=0,until=2,big="×1.5",items=[I(k="domino",v=1,name="1"),I(k="domino",v=1.5,name="1.5"),I(k="domino",v=2.25,name="2.25"),I(k="domino",v=3.375,name="3.4")]),
    I(s=2,big="5 mm",items=[I(k="domino",v=5,name="DOMINO 1",val="5 mm"),I(k="rice",v=6,name="RICE",val="6 mm")]),
    I(s=3,big="19 cm",items=[I(k="domino",v=19.2,name="DOMINO 10",val="19 cm"),I(k="bottle",v=21,name="BOTTLE",val="21 cm")]),
    I(s=4,big="4.9 m",items=[I(k="domino",v=4.9,name="DOMINO 18",val="4.9 m"),I(k="giraffe",v=5,name="GIRAFFE",val="5 m")]),
    I(s=5,big="426 m",items=[I(k="domino",v=426,name="DOMINO 29",val="426 m"),I(k="empire",v=381,name="EMPIRE STATE",val="381 m")]),
    I(s=6,big="so small,<br>you'd <em>laugh.</em>",phrase=1)],
49:[I(s=0,big="0.1 mm",items=[I(k="stack",v=.1,name="PAPER",val="0.1 mm"),I(k="hair",v=.07,name="HAIR",val="0.07 mm")]),
    I(s=1,big="×2",items=[I(k="stack",v=1,name="0"),I(k="stack",v=2,name="1"),I(k="stack",v=4,name="2"),I(k="stack",v=8,name="3")]),
    I(s=2,big="10 cm",items=[I(k="stack",v=10.2,name="10 FOLDS",val="10 cm"),I(k="mug",v=9.5,name="MUG",val="9.5 cm")]),
    I(s=3,big="105 m",items=[I(k="stack",v=105,name="20 FOLDS",val="105 m"),I(k="liberty",v=93,name="LIBERTY",val="93 m")]),
    I(s=4,big="107 km",items=[I(k="stack",v=107,name="30 FOLDS",val="107 km"),I(k="karman",v=100,name="SPACE",val="100 km")]),
    I(s=5,big="439,805 km",items=[I(k="stack",v=439805,name="42 FOLDS"),I(k="moon",v=384400,name="MOON",val="384,400 km")]),
    I(s=6,big="fold <em>three.</em>",phrase=1)],
50:[I(s=0,big="#1",items=[I(k="bamboo",v=1,name="BAMBOO")]),
    I(s=1,big="91 cm",items=[I(k="bamboo",v=91,name="ONE DAY",val="91 cm"),I(k="bottle",v=21,name="BOTTLE",val="21 cm")]),
    I(s=2,big="3.8 cm",items=[I(k="bamboo",v=3.8,name="ONE HOUR",val="3.8 cm"),I(k="ball",v=4.3,name="GOLF BALL",val="4.3 cm")]),
    I(s=3,big="20 m",items=[I(k="bamboo",v=20,name="2 MONTHS",val="20 m"),I(k="giraffe",v=5,name="GIRAFFE",val="5 m")]),
    I(s=4,big="<em>Roots.</em>",items=[I(k="bamboo",v=2,name="ABOVE"),I(k="roots",v=60,name="BELOW",val="YEARS",dir="down")]),
    I(s=5,big="absolutely<br><em>nothing.</em>",phrase=1)],
51:[I(s=0,big="C",pair=1,items=[I(k="diamond",v=1,name="PURE CARBON")]),
    I(s=1,big="C = C",pair=1,items=[I(k="pencil",v=1,name="GRAPHITE"),I(k="diamond",v=1,name="DIAMOND")]),
    I(s=2,big="<em>Pressure.</em>",phrase=1),
    I(s=3,big="150 km",items=[I(k="everest",v=8.8,name="EVEREST",val="8.8 km"),I(k="depth",v=150,name="DIAMONDS FORM",val="150 km",dir="down")]),
    I(s=4,big="1,000 °C",items=[I(k="thermo",v=1000,name="DIAMOND",val="1,000 °C"),I(k="thermo",v=1150,name="LAVA",val="1,150 °C")]),
    I(s=5,big="<em>Diamond.</em>",phrase=1),
    I(s=6,big="It <em>transforms</em> it.",phrase=1)],
}
FR={48:825,49:160,50:160,51:160}
for n,slides in SL.items():
  d=f"drafts/{n}_vo";pdir=f"{d}/el_prof2"
  pv,sr=rd(f"{pdir}/voice_orig.wav");pp=json.load(open(f"{pdir}/parts_orig.json"))
  pdur=len(pv)/sr
  bv,_=rd(f"{d}/el_bridge3/voice.wav");bp=json.load(open(f"{d}/el_bridge3/parts.json"))
  bs=pdur+.45;T=bs+len(bv)/sr+.05
  full=np.zeros(int(T*sr)+1,np.float32);full[:len(pv)]+=pv;i=int(bs*sr);full[i:i+len(bv)]+=bv[:len(full)-i];wr(f"{d}/teacher3.wav",full,sr)
  PPL=[round(x,3) for x in pp["parts"]]+[round(bs+bp["parts"][0],3)];OFF=.2;D1=round(T+OFF,2)
  open(f"{d}/teacher3_parts.js","w").write("window.PP="+json.dumps(PPL)+";")
  P=[x+OFF for x in PPL]
  if n==48:m=[[0,P[2],1,172],[P[2],P[5],175,640],[P[5],D1,640,730]]
  elif n==49:m=[[0,P[2],1,22],[P[2],P[5],22,140],[P[5],D1,140,160]]
  elif n==50:m=[[0,P[4],20,160],[P[4],D1,1,6]]
  else:m=[[0,P[3],1,28],[P[3],P[5],28,80],[P[5],D1,81,160]]
  sp=dict(off=OFF,dur=D1,frames=dict(dir=f"{n}_vo/frames",count=FR[n]),map=m,slides=slides)
  open(f"drafts/{n}a_presentation2.html","w").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{n} presentation</title></head><body>\n<script src="{n}_vo/teacher3_parts.js"></script>\n<script>window.DSPEC={json.dumps(sp,ensure_ascii=False)};</script>\n<script src="lib/slides2.js"></script>\n</body></html>\n')
  print(n,"part1",D1,"PP",PPL)

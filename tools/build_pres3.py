"""Baut Teil 1 (schlichte Präsentation): KURZE Einleitung (~7–8 s) + Brückensatz, Folien-Seiten NNa_presentation2.html."""
import json,wave,numpy as np
def rd(p):
  w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32),w.getframerate()
def wr(p,a,sr):
  w=wave.open(p,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(np.clip(a,-32767,32767).astype(np.int16).tobytes())
I=lambda **k:k
SL={
48:[I(s=0,big="×1.5",items=[I(k="domino",v=1,name="1"),I(k="domino",v=1.5,name="1.5"),I(k="domino",v=2.25,name="2.25"),I(k="domino",v=3.375,name="3.4")]),
    I(s=1,big="426 m",items=[I(k="domino",v=426,name="DOMINO 29",val="426 m"),I(k="empire",v=381,name="EMPIRE STATE",val="381 m")]),
    I(s=2,big="so small,<br>you'd <em>laugh.</em>",phrase=1)],
49:[I(s=0,big="42 folds",items=[I(k="stack",v=439805,name="PAPER",val="439,805 km"),I(k="moon",v=384400,name="MOON",val="384,400 km")]),
    I(s=1,big="fold <em>three.</em>",phrase=1)],
50:[I(s=0,big="91 cm",items=[I(k="bamboo",v=91,name="ONE DAY",val="91 cm"),I(k="bottle",v=21,name="BOTTLE",val="21 cm")]),
    I(s=1,big="<em>Roots.</em>",items=[I(k="bamboo",v=2,name="ABOVE"),I(k="roots",v=60,name="BELOW",val="YEARS",dir="down")]),
    I(s=2,big="absolutely<br><em>nothing.</em>",phrase=1)],
51:[I(s=0,big="C = C",pair=1,items=[I(k="pencil",v=1,name="PENCIL"),I(k="diamond",v=1,name="DIAMOND")]),
    I(s=1,big="<em>Pressure.</em>",phrase=1),
    I(s=2,big="It <em>transforms</em> it.",phrase=1)],
}
LAY={48:"",49:"bottom serif",50:"clear",51:"serif"}
FR={48:825,49:160,50:160,51:160}
for n,slides in SL.items():
  d=f"drafts/{n}_vo";pdir=f"{d}/el_short"
  pv,sr=rd(f"{pdir}/voice.wav");pp=json.load(open(f"{pdir}/parts.json"))
  pdur=len(pv)/sr
  bv,_=rd(f"{d}/el_bridge3/voice.wav");bp=json.load(open(f"{d}/el_bridge3/parts.json"))
  bs=pdur+.3;T=bs+len(bv)/sr+.05
  full=np.zeros(int(T*sr)+1,np.float32);full[:len(pv)]+=pv;i=int(bs*sr);full[i:i+len(bv)]+=bv[:len(full)-i];wr(f"{d}/teacher3.wav",full,sr)
  PPL=[round(x,3) for x in pp["parts"]]+[round(bs+bp["parts"][0],3)];OFF=.2;D1=round(T+OFF,2)
  open(f"{d}/teacher3_parts.js","w").write("window.PP="+json.dumps(PPL)+";")
  P=[x+OFF for x in PPL]
  if n==48:m=[[0,D1,1,760]]
  elif n==49:m=[[0,P[1],60,160],[P[1],D1,22,30]]
  elif n==50:m=[[0,P[1],20,160],[P[1],D1,1,6]]
  else:m=[[0,D1,1,160]]
  sp=dict(off=OFF,dur=D1,frames=dict(dir=f"{n}_vo/frames",count=FR[n]),map=m,slides=slides,layout=LAY[n])
  open(f"drafts/{n}a_presentation2.html","w").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{n} presentation</title></head><body>\n<script src="{n}_vo/teacher3_parts.js"></script>\n<script>window.DSPEC={json.dumps(sp,ensure_ascii=False)};</script>\n<script src="lib/slides2.js"></script>\n</body></html>\n')
  print(n,"part1",D1,"PP",PPL)

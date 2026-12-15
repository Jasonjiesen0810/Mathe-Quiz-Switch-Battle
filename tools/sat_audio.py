"""Ruhige 'Satisfying'-Klangspur für Teil 1, erzeugt aus den Ereignissen der Simulation (keine fremde Musik).
Aufruf: python3 tools/sat_audio.py <events.json> <tp> <dauer> <ausgabe.wav>
Klangteppich (sanfte Akkorde) + weicher Ton je Aufprall (Pentatonik, jede Kugel eigener Ton) + leises Klicken beim Reißen
+ 'Plopp' beim Ausscheiden; bei tp bremst alles ab wie ein angehaltenes Tonband."""
import json,sys,wave,numpy as np
EV=json.load(open(sys.argv[1]));TP=float(sys.argv[2]);DUR=float(sys.argv[3]);out=sys.argv[4];SR=48000
HARD=len(sys.argv)>5 and sys.argv[5]=="black"   # harter Schnitt statt Tonband-Stopp
N=int(DUR*SR);t=np.arange(N)/SR;y=np.zeros(N,np.float32)
# Tonband-Stopp: Geschwindigkeit fällt nach tp in 0,45 s auf 0
spd=np.ones(N);m=t>=TP;spd[m]=np.clip(1-(t[m]-TP)/.45,0,1)**1.5
ph_t=np.cumsum(spd)/SR  # "Bandzeit"
amp_stop=np.where(t<TP,1,np.clip(1-(t-TP)/.45,0,1))
# Klangteppich: Am(add9) → Fmaj7 → C(add9) → G6, je 2,25 s
CH=[[220,261.63,329.63,493.88],[174.61,220,261.63,329.63],[130.81*2,329.63,392,587.33],[196,246.94,293.66,329.63]]
pad=np.zeros(N)
for k,ch in enumerate(CH*3):
  a=k*2.25;env=np.clip((ph_t-a)/.9,0,1)*np.clip((a+2.25+.9-ph_t)/.9,0,1)
  for f in ch:
    for det in (-.6,.6):pad+=env*np.sin(2*np.pi*(f+det)*ph_t)*.5+env*.15*np.sin(2*np.pi*2*(f+det)*ph_t)
pad*=.022*np.clip(t/1.5,0,1)*amp_stop
if not any(e[0]=="note" for e in EV):y+=pad.astype(np.float32)
def put(sig,at):
  i=int(at*SR);j=min(N,i+len(sig));
  if i<N and j>i:y[i:j]+=sig[:j-i]
NOTES=[440,523.25,587.33,659.25,783.99,880]
last={}
for e in EV:
  kind,at=e[0],e[1]
  if at>=TP:continue
  if kind=="bounce":
    f=NOTES[e[2]%6];n=np.arange(int(1.2*SR))/SR;env=np.exp(-n*4.5)*np.clip(n/.004,0,1)
    put((np.sin(2*np.pi*f*n)+.35*np.sin(2*np.pi*2*f*n)+.12*np.sin(2*np.pi*3*f*n))*env*.16,at)
  elif kind=="note":
    # Klavierähnlicher Ton (Obertöne, schneller Anschlag, langes Ausklingen) – Tonhöhe aus der Melodie
    f=440*2**((e[2]-69)/12);L=max(1.4,e[3]+1.0);n=np.arange(int(L*SR))/SR;env=np.clip(n/.003,0,1)*np.exp(-n*3.2)
    sig=sum(a*np.sin(2*np.pi*f*h*n)*np.exp(-n*h*.9) for h,a in ((1,1),(2,.45),(3,.2),(4,.1)))
    put(sig*env*.22,at)
  elif kind=="ring":
    # Ring zerbricht: aufsteigender Glockenakkord (je Ebene höher) + weiches Glitzern
    base=NOTES[e[2]%6]*(2 if e[2]>=6 else 1);n=np.arange(int(2.0*SR))/SR
    for j,mul in enumerate((1,1.25,1.5,2)):
      put(np.sin(2*np.pi*base*mul*n)*np.exp(-n*2.2)*np.clip(n/.006,0,1)*.07,at+j*.045)
    nz=np.random.default_rng(int(at*1000)).standard_normal(int(.5*SR));sh=np.convolve(nz,np.ones(4)/4,'same')*np.exp(-np.arange(len(nz))/SR*7)
    put(np.diff(np.concatenate([[0],sh]))*.05,at)
  elif kind=="chime":
    f=NOTES[e[2]%6]*(2 if e[2]>=9 else 1);n=np.arange(int(.7*SR))/SR;put(np.sin(2*np.pi*f*n)*np.exp(-n*7)*np.clip(n/.004,0,1)*.035,at)
  elif kind=="land":
    if at-last.get("land",-1)<.045:continue
    last["land"]=at;f=NOTES[e[2]%6]*2;n=np.arange(int(.12*SR))/SR;put(np.sin(2*np.pi*f*n)*np.exp(-n*40)*.07,at)
  elif kind=="cut":
    if at-last.get("cut",-1)<.07:continue
    last["cut"]=at;n=np.arange(int(.06*SR))/SR;put(np.sin(2*np.pi*2600*n)*np.exp(-n*70)*.05,at)
  elif kind=="clack":
    if at-last.get("clack",-1)<.1:continue
    last["clack"]=at;n=np.arange(int(.05*SR))/SR;put(np.sin(2*np.pi*1100*n)*np.exp(-n*90)*.12,at)
  elif kind=="out":
    n=np.arange(int(.35*SR))/SR;f=420*np.exp(-n*4);put(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-n*9)*.35,at)
    nz=np.random.default_rng(int(at*1000)).standard_normal(int(.08*SR));put(nz*np.exp(-np.arange(len(nz))/SR*60)*.08,at)
if HARD:
  i=int(TP*SR);y[i:]=0;y[max(0,i-int(.004*SR)):i]*=np.linspace(1,0,i-max(0,i-int(.004*SR)))
y/=max(1,np.abs(y).max()/.9)
w=wave.open(out,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes())
print("bed",out,len(EV),"Ereignisse")

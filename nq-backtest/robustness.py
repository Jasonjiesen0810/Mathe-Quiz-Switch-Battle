"""Stabilität von noise_area, ausschließlich 2015-2022. Diagnose, keine Parameterauswahl."""
import numpy as np

from research import SPLIT, frame, load, noise_area, show, stats

D = load()
dev = np.asarray(D.dates < SPLIT)
base = noise_area(D)
t = frame(D, base)
rows = {"basis": stats(D, t, dev), "long": stats(D, t[t.side == 1], dev), "short": stats(D, t[t.side == -1], dev)}
for m in (0.8, 0.9, 1.1, 1.2):
    rows[f"Zone x{m}"] = stats(D, frame(D, noise_area(D, mult=m)), dev)
for s in (15, 60):
    rows[f"alle {s} min"] = stats(D, frame(D, noise_area(D, step=s)), dev)
rows["Slippage 1 Tick"] = stats(D, frame(D, base, slip=0.25), dev)
rows["Slippage 4 Ticks"] = stats(D, frame(D, base, slip=1.0), dev)
rows["MNQ-Gebühr"] = stats(D, frame(D, base, commission=0.75), dev)
show(rows)

x = t[t.date < SPLIT]
print("\nPro Jahr, % ohne Hebel:", (100 * x.groupby(x.date.dt.year).ret.sum()).round(1).to_dict())
r = x.groupby("date").ret.sum().sort_values()
print(f"Summe {100 * r.sum():.1f} %, ohne die 10 besten Tage {100 * r[:-10].sum():.1f} %")
print("Schlechtester Tag %.2f %%, bester %.2f %%" % (100 * r.iloc[0], 100 * r.iloc[-1]))
s = (x.net <= 0).astype(int)
print("Längste Verlustserie (Trades):", int(s.groupby((s == 0).cumsum()).sum().max()))

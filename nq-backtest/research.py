"""Vergleich von sechs Intraday-Strategien auf NQ unter gleichen Bedingungen.

    python research.py              nur Entwicklungszeitraum 2015-2022
    python research.py --holdout X  Strategie X einmalig auf 2023-2025 prüfen

VORAB festgelegte Hürde (Entwicklungszeitraum, nach Kosten):
  1. t-Wert der Tagesrenditen >= 2,4 (einseitig 5 %, Bonferroni-korrigiert für 6 Tests)
  2. mindestens 6 von 8 Jahren positiv
Nur wer beides schafft, darf in den Holdout.

Signale nutzen nur geschlossene Minuten; ausgeführt wird zur Eröffnung der nächsten Minute.
Jede Strategie liefert Trades (Tag, Einstiegsminute, Ausstiegsminute, Seite, Einstieg, Ausstieg).
"""
import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
SLIP = 0.5           # Punkte je Order (2 Ticks)
COMMISSION = 0.225   # Punkte hin und zurück
N = 390              # Minuten 9:30-16:00
LOOKBACK = 14
T_MIN, YEARS_MIN = 2.4, 6
SPLIT = pd.Timestamp("2023-01-01")


@dataclass
class Data:
    dates: pd.DatetimeIndex
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray

    def __post_init__(self):
        tp = (self.h + self.l + self.c) / 3
        self.vwap = (tp * self.v).cumsum(1) / np.maximum(self.v.cumsum(1), 1)
        self.tp = tp


def load(folder=HERE / "data"):
    df = pd.concat([pd.read_parquet(f) for f in sorted(Path(folder).glob("NQ_1min_*.parquet"))])
    df = df.drop_duplicates("timestamp")
    ts = df.timestamp.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
    df["i"] = ts.dt.hour * 60 + ts.dt.minute - 570
    df["d"] = ts.dt.tz_localize(None).dt.normalize()
    df = df[(df.i >= 0) & (df.i < N)]
    piv = {k: df.pivot(index="d", columns="i", values=k).reindex(columns=range(N))
           for k in ("open", "high", "low", "close", "volume")}
    # Halbe Handelstage und Tage mit Datenlücken entfallen
    ok = (piv["close"].notna().sum(axis=1) >= N - 5) & piv["open"][0].notna()
    c = piv["close"][ok].ffill(axis=1)
    fill = lambda k: piv[k][ok].fillna(c).to_numpy(float)
    return Data(c.index, fill("open"), fill("high"), fill("low"), c.to_numpy(float),
                piv["volume"][ok].fillna(0).to_numpy(float))


def rolling_prev(x, n=LOOKBACK):
    """Mittel der n VORTAGE (ohne den aktuellen Tag)."""
    return pd.DataFrame(x).rolling(n).mean().shift(1).to_numpy()


def bracket(D, d, e, side, stop, target=None):
    """Einstieg zur Eröffnung von Minute e, dann Stop/Ziel/Börsenschluss. Stop hat Vorrang."""
    entry = D.o[d, e]
    if (entry - stop) * side <= 0:
        return None
    for m in range(e, N):
        adverse = D.l[d, m] if side == 1 else D.h[d, m]
        if (adverse - stop) * side <= 0:
            px = D.o[d, m] if (D.o[d, m] - stop) * side < 0 else stop
            return d, e, m, side, entry, px
        if target is not None:
            best = D.h[d, m] if side == 1 else D.l[d, m]
            if (best - target) * side > 0:
                return d, e, m, side, entry, target
    return d, e, N - 1, side, entry, D.c[d, -1]


def noise_area(D, mult=1.0, step=30):
    """Zarattini, Aziz, Barbon (2024): Ausbruch aus der für die Uhrzeit üblichen
    Schwankungszone, Nachziehstop an Zone/VWAP, Prüfung alle 30 Minuten."""
    sigma = rolling_prev(np.abs(D.c / D.o[:, :1] - 1)) * mult
    out = []
    for d in range(LOOKBACK, len(D.c)):
        hi, lo = max(D.o[d, 0], D.c[d - 1, -1]), min(D.o[d, 0], D.c[d - 1, -1])
        pos = 0
        for m in range(step - 1, N - 1, step):
            px, up, dn, vw = D.c[d, m], hi * (1 + sigma[d, m]), lo * (1 - sigma[d, m]), D.vwap[d, m]
            want = pos
            if pos == 1 and px < max(up, vw) or pos == -1 and px > min(dn, vw):
                want = 0
            if px > max(up, vw):
                want = 1
            elif px < min(dn, vw):
                want = -1
            if want != pos:
                if pos:
                    out.append((d, e, m + 1, pos, entry, D.o[d, m + 1]))
                pos, e, entry = want, m + 1, D.o[d, m + 1]
        if pos:
            out.append((d, e, N - 1, pos, entry, D.c[d, -1]))
    return out


def last_half_hour(D):
    """Gao, Han, Li, Zhou (2018): Rendite Vortagesschluss bis 10:00 sagt die letzte halbe Stunde voraus."""
    out = []
    for d in range(1, len(D.c)):
        side = int(np.sign(D.c[d, 29] - D.c[d - 1, -1]))
        if side:
            out.append((d, 360, N - 1, side, D.o[d, 360], D.c[d, -1]))
    return out


def orb_volume(D):
    """Zarattini, Aziz (2023/24): Richtung der ersten 5 Minuten, nur bei überdurchschnittlichem
    Volumen. Stop am anderen Ende der Spanne, Ziel 10R oder Börsenschluss."""
    v5 = D.v[:, :5].sum(1)
    avg = rolling_prev(v5)[:, 0]
    out = []
    for d in range(LOOKBACK, len(D.c)):
        side = int(np.sign(D.c[d, 4] - D.o[d, 0]))
        if side and v5[d] > avg[d]:
            stop = D.l[d, :5].min() if side == 1 else D.h[d, :5].max()
            out.append(bracket(D, d, 5, side, stop, D.o[d, 5] + 10 * (D.o[d, 5] - stop)))
    return [t for t in out if t]


def vwap_trend(D):
    """Zarattini, Aziz (2023): long über, short unter VWAP, Wechsel bei jedem Minutenschluss."""
    out = []
    for d in range(len(D.c)):
        s = np.sign(D.c[d] - D.vwap[d]).astype(int)
        pos = 0
        for m in range(N - 1):
            if s[m] and s[m] != pos:
                if pos:
                    out.append((d, e, m + 1, pos, entry, D.o[d, m + 1]))
                pos, e, entry = s[m], m + 1, D.o[d, m + 1]
        if pos:
            out.append((d, e, N - 1, pos, entry, D.c[d, -1]))
    return out


def accumulation(D, box=30, tight=0.6):
    """Eigene Definition nach Wyckoff: 30 Minuten enge Spanne (< 60 % des für die Uhrzeit
    Üblichen) bei mindestens normalem Volumen, dann Minutenschluss außerhalb der Box."""
    ends = list(range(box, 300, 5))
    rng = np.stack([(D.h[:, e - box:e].max(1) - D.l[:, e - box:e].min(1)) / D.o[:, 0] for e in ends], 1)
    vol = np.stack([D.v[:, e - box:e].sum(1) for e in ends], 1)
    good = (rng < tight * rolling_prev(rng)) & (vol >= rolling_prev(vol))
    out = []
    for d in range(LOOKBACK, len(D.c)):
        for n in np.nonzero(good[d])[0]:
            e = ends[n]
            hi, lo = D.h[d, e - box:e].max(), D.l[d, e - box:e].min()
            w = D.c[d, e:e + 60]
            brk = np.nonzero((w > hi) | (w < lo))[0]
            if len(brk):
                m = e + brk[0]
                side = 1 if D.c[d, m] > hi else -1
                t = bracket(D, d, m + 1, side, lo if side == 1 else hi)
                if t:
                    out.append(t)
                break   # höchstens ein Trade pro Tag
    return out


def value_area(tp, v, share=0.7):
    width = tp[0] * 0.0005
    b = np.floor(tp / width).astype(int)
    base = b.min()
    hist = np.bincount(b - base, weights=v)
    lo = hi = int(hist.argmax())
    while hist[lo:hi + 1].sum() < share * hist.sum():
        below = hist[lo - 1] if lo else -1
        above = hist[hi + 1] if hi + 1 < len(hist) else -1
        if above >= below:
            hi += 1
        else:
            lo -= 1
    return (lo + base) * width, (hi + 1 + base) * width


def profile_80(D):
    """Volume Profile, "80-%-Regel": Eröffnung außerhalb der Value Area des Vortags, zwei
    30-Minuten-Schlüsse darin -> Trade zur anderen Seite, Stop am Tagesextrem."""
    out = []
    for d in range(1, len(D.c)):
        lo, hi = value_area(D.tp[d - 1], D.v[d - 1])
        side = 1 if D.o[d, 0] < lo else -1 if D.o[d, 0] > hi else 0
        if not side:
            continue
        inside = [lo < D.c[d, m] < hi for m in range(29, 300, 30)]
        n = next((k for k in range(1, len(inside)) if inside[k] and inside[k - 1]), None)
        if n is None:
            continue
        e = 30 * (n + 1)
        target = hi if side == 1 else lo
        if (target - D.o[d, e]) * side <= 0:
            continue
        stop = D.l[d, :e].min() if side == 1 else D.h[d, :e].max()
        t = bracket(D, d, e, side, stop, target)
        if t:
            out.append(t)
    return out


STRATEGIES = {"noise_area": noise_area, "last_half_hour": last_half_hour, "orb_volume": orb_volume,
              "vwap_trend": vwap_trend, "accumulation": accumulation, "profile_80": profile_80}


def frame(D, trades, slip=SLIP, commission=COMMISSION):
    t = pd.DataFrame(trades, columns=["d", "e", "x", "side", "entry", "exit"])
    t["gross"] = (t.exit - t.entry) * t.side
    t["net"] = t.gross - 2 * slip - commission
    t["date"] = D.dates[t.d]
    t["ret"], t["gret"] = t.net / t.entry, t.gross / t.entry
    return t


def stats(D, t, mask):
    """Tagesrenditen auf den Kontraktwert ohne Hebel; Tage ohne Trade zählen als 0."""
    days = D.dates[mask]
    t = t[t.date.isin(days)]
    r = t.groupby("date").ret.sum().reindex(days, fill_value=0)
    g = t.groupby("date").gret.sum().reindex(days, fill_value=0)
    tv = lambda x: x.mean() / x.std() * np.sqrt(len(x))
    eq = np.concatenate([[0], r.cumsum()])
    y = r.groupby(r.index.year).sum()
    return {"trades": len(t), "treffer_%": 100 * (t.net > 0).mean(), "brutto_bp": 1e4 * t.gret.mean(),
            "netto_bp": 1e4 * t.ret.mean(), "rendite_%/J": 100 * r.mean() * 252,
            "sharpe": r.mean() / r.std() * 252 ** .5, "t_brutto": tv(g), "t_netto": tv(r),
            "max_DD_%": 100 * (np.maximum.accumulate(eq) - eq).max(), "jahre_plus": int((y > 0).sum()),
            "jahre": len(y)}


def show(rows):
    print(pd.DataFrame(rows).T.round(2).to_string())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", choices=STRATEGIES)
    a = ap.parse_args()
    D = load()
    dev = np.asarray(D.dates < SPLIT)
    passed = lambda s: s["t_netto"] >= T_MIN and s["jahre_plus"] >= YEARS_MIN
    if a.holdout:
        t = frame(D, STRATEGIES[a.holdout](D))
        if not passed(stats(D, t, dev)):
            raise SystemExit("Hürde nicht geschafft, Holdout bleibt gesperrt.")
        show({"2015-2022": stats(D, t, dev), "2023-2025": stats(D, t, ~dev)})
        return
    print(f"Entwicklung: {dev.sum()} Tage, {D.dates[dev][0].date()} bis {D.dates[dev][-1].date()}")
    rows = {}
    for name, f in STRATEGIES.items():
        rows[name] = stats(D, frame(D, f(D)), dev)
    hold = [(d, 0, N - 1, 1, D.o[d, 0], D.c[d, -1]) for d in range(len(D.c))]
    show(rows | {"(immer long 9:30-16)": stats(D, frame(D, hold), dev)})
    print("Hürde geschafft:", [k for k, s in rows.items() if passed(s)] or "keine")


if __name__ == "__main__":
    main()

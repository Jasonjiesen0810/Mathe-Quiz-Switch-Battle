"""Liquidity Sweep + FVG auf NQ: Signale auf 5-Minuten-Kerzen, Ausführung auf 1-Minuten-Kerzen.

Alle Zeiten sind Minuten seit Mitternacht in New York. Shorts sind exakt gespiegelte
Longs: Die Preise werden mit -1 multipliziert und derselbe Code läuft noch einmal.
"""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

TICK = 0.25


@dataclass(frozen=True)
class Params:
    london_start: int = 3 * 60
    london_end: int = 9 * 60 + 30
    window_start: int = 9 * 60 + 30
    window_end: int = 11 * 60        # Sweep muss vorher beginnen
    reclaim_bars: int = 3            # 3 x 5 min = 15 min, Sweep-Kerze eingeschlossen
    fvg_wait_bars: int = 2           # FVG spätestens so viele Kerzen nach dem Reclaim
    require_fvg: bool = True         # False: Markteinstieg direkt nach dem Reclaim
    entry_deadline: int = 12 * 60    # Limit-Order verfällt
    flat_time: int = 15 * 60 + 55    # Zwangsausstieg
    target_r: float = 2.0
    slippage: float = 2 * TICK       # je Stop- oder Market-Order, in Punkten
    commission: float = 0.225        # Hin und zurück in Punkten (4,50 $ bei NQ)


@dataclass
class Day:
    date: object
    minute: np.ndarray
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray

    def flipped(self):
        return Day(self.date, self.minute, -self.o, -self.l, -self.h, -self.c)


def load_days(folder):
    files = sorted(Path(folder).glob("NQ_1min_*.parquet"))
    if not files:
        raise SystemExit("Keine Daten gefunden. Zuerst: python download_data.py")
    df = pd.concat([pd.read_parquet(f) for f in files])
    df = df.drop_duplicates("timestamp").sort_values("timestamp")
    ts = df["timestamp"].dt.tz_localize("UTC").dt.tz_convert("America/New_York")
    df["minute"] = ts.dt.hour * 60 + ts.dt.minute
    df["date"] = ts.dt.date
    df = df[(df.minute >= 120) & (df.minute < 16 * 60)]
    days = []
    for date, g in df.groupby("date"):
        m = g.minute.to_numpy()
        # Nur Tage mit nahezu vollständigem Vormittag
        if ((m >= 180) & (m < 720)).sum() < 500:
            continue
        days.append(Day(date, m, *(g[k].to_numpy(float) for k in ("open", "high", "low", "close"))))
    return days


def bars5(day, start, end):
    """5-Minuten-Kerzen als Liste (Startminute, open, high, low, close)."""
    out = []
    for t in range(start, end, 5):
        a, b = np.searchsorted(day.minute, [t, t + 5])
        if b > a:
            out.append((t, day.o[a], day.h[a:b].max(), day.l[a:b].min(), day.c[b - 1]))
    return out


def find_long_setup(day, p):
    """Erstes Long-Setup des Tages oder None. Nutzt nur Kerzen, die bei `ready` geschlossen sind."""
    lon = (day.minute >= p.london_start) & (day.minute < p.london_end)
    if not lon.any():
        return None
    level = day.l[lon].min()
    # Endet London vor dem Handelsfenster, darf das Tief bis dahin nicht gebrochen sein.
    between = (day.minute >= p.london_end) & (day.minute < p.window_start)
    if between.any() and day.l[between].min() < level:
        return None

    bars = bars5(day, p.window_start, p.entry_deadline)
    i = next((n for n, b in enumerate(bars) if b[0] < p.window_end and b[3] < level), None)
    if i is None:
        return None
    j = next((n for n in range(i, min(i + p.reclaim_bars, len(bars))) if bars[n][4] > level), None)
    if j is None:
        return None
    if not p.require_fvg:
        stop = min(b[3] for b in bars[i:j + 1]) - TICK
        return dict(ready=bars[j][0] + 5, limit=None, stop=stop)
    # FVG: Tief der 3. Kerze über dem Hoch der 1.; die mittlere Kerze liegt ab dem Sweep.
    for k in range(max(j, i + 1, 2), min(j + p.fvg_wait_bars + 1, len(bars))):
        if bars[k][3] > bars[k - 2][2] and bars[k][4] > level:
            stop = min(b[3] for b in bars[i:k + 1]) - TICK
            return dict(ready=bars[k][0] + 5, limit=bars[k][3], stop=stop)
    return None


def simulate_long(day, setup, p):
    """Führt ein Setup auf 1-Minuten-Kerzen aus. Bei Unklarheit gilt die schlechtere Variante."""
    n = np.searchsorted(day.minute, setup["ready"])
    last = np.searchsorted(day.minute, p.flat_time)   # erste Kerze ab dem Zwangsausstieg
    stop = setup["stop"]
    if setup["limit"] is None:
        if n >= last or day.minute[n] >= p.entry_deadline:
            return None
        e, entry = n, day.o[n] + p.slippage * setup.get("entry_slip", 1)
    else:
        # Limit gilt erst als gefüllt, wenn der Kurs einen Tick hindurch handelt.
        end = np.searchsorted(day.minute, p.entry_deadline)
        hit = np.nonzero(day.l[n:end] <= setup["limit"] - TICK)[0]
        if not len(hit):
            return None
        e = n + hit[0]
        entry = min(setup["limit"], day.o[e])
    if entry <= stop:
        return None
    risk = entry - stop
    target = entry + p.target_r * risk

    exit_price = reason = None
    for m in range(e, last):
        if day.l[m] <= stop:
            exit_price = min(stop, day.o[m] if m > e else stop) - p.slippage
            reason = "stop"
        elif day.h[m] >= target + TICK and (m > e or setup["limit"] is None):
            # In der Füllkerze eines Limits könnte das Hoch vor dem Einstieg liegen.
            exit_price, reason = target, "target"
        if reason:
            break
    else:
        m = last - 1
        exit_price, reason = day.c[m] - p.slippage, "time"
    points = exit_price - entry - p.commission
    return dict(entry_min=int(day.minute[e]), exit_min=int(day.minute[m]), entry=entry,
                stop=stop, risk=risk, reason=reason, points=points, r=points / risk,
                gross_r=(points + p.commission) / risk)


def run(days, p=Params()):
    """Höchstens ein Long und ein Short pro Tag, nie zwei Positionen gleichzeitig."""
    rows = []
    for idx, day in enumerate(days):
        today = []
        for side, d in ((1, day), (-1, day.flipped())):
            s = find_long_setup(d, p)
            t = simulate_long(d, s, p) if s else None
            if t:
                t["entry"] *= side
                t["stop"] *= side
                today.append(dict(date=day.date, day_idx=idx, side=side, **t))
        today.sort(key=lambda t: t["entry_min"])
        if len(today) == 2 and today[1]["entry_min"] <= today[0]["exit_min"]:
            today.pop()
        rows += today
    return pd.DataFrame(rows)


def random_benchmark(days, trades, p=Params(), runs=500, seed=1, spread=20):
    """Gleiche Uhrzeit, Richtung und Stop-Distanz, aber an einem zufälligen Nachbartag
    (bis zu `spread` Handelstage entfernt, also ähnliche Marktphase). Durchschnitts-R je Lauf."""
    rng = np.random.default_rng(seed)
    per_trade = []
    for t in trades.itertuples():
        pool = []
        for off in range(-spread, spread + 1):
            q = t.day_idx + off
            if off == 0 or not 0 <= q < len(days):
                continue
            d = days[q] if t.side == 1 else days[q].flipped()
            n = np.searchsorted(d.minute, t.entry_min)
            if n >= len(d.minute):
                continue
            # entry_slip=0: das Original steigt per Limit ein und zahlt dort auch keine Slippage
            res = simulate_long(d, dict(ready=t.entry_min, limit=None, stop=d.o[n] - t.risk,
                                        entry_slip=0), p)
            if res:
                pool.append(res["r"])
        per_trade.append(np.array(pool))
    return np.array([np.mean([x[rng.integers(len(x))] for x in per_trade if len(x)])
                     for _ in range(runs)])

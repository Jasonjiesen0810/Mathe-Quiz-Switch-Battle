"""Gegenprobe des letzten Monats mit einer zweiten Kursquelle (MT5 NAS100, 5-Minuten-Kerzen).

Dateien nach data_mt5/: https://huggingface.co/datasets/bnq-ii/MT5_FivePercentOnline-Real_NAS100 (Ordner 5m/)
Gleiche Regeln; nur der VWAP ist wegen der gröberen Kerzen minimal anders.
"""
import pandas as pd

import research as R
from recent import END, MNQ, MNQ_COMMISSION, START

R.N = 78   # 5-Minuten-Kerzen von 9:30 bis 16:00


def load5():
    df = pd.concat([pd.read_parquet(f) for f in sorted((R.HERE / "data_mt5").glob("*.parquet"))])
    df = df.drop_duplicates("time")
    ts = pd.to_datetime(df.time, unit="s", utc=True).dt.tz_convert("America/New_York")
    df["i"] = (ts.dt.hour * 60 + ts.dt.minute - 570) // 5
    df["d"] = ts.dt.tz_localize(None).dt.normalize()
    df = df[(df.i >= 0) & (df.i < R.N) & (df.d.dt.weekday < 5) & (ts.dt.hour * 60 + ts.dt.minute >= 570)]
    piv = {k: df.pivot(index="d", columns="i", values=k).reindex(columns=range(R.N))
           for k in ("open", "high", "low", "close", "volume")}
    n = piv["close"].notna().sum(axis=1)
    ok = n >= R.N - 1
    print("Ausgelassen:", {str(d.date()): int(k) for d, k in n[~ok].items()})
    a = [piv[k][ok].ffill(axis=1).bfill(axis=1) for k in ("open", "high", "low", "close", "volume")]
    return R.Data(a[0].index, *(x.to_numpy(float) for x in a))


D = load5()
print("30.11. vorhanden:", pd.Timestamp("2026-11-30") in D.dates, "| 23.11.:", pd.Timestamp("2026-11-23") in D.dates)
t = R.frame(D, R.noise_area(D, step=6), commission=MNQ_COMMISSION)
t = t[t.date.between(START, END)]
clock = lambda m: f"{(570 + 5 * m) // 60:02d}:{(570 + 5 * m) % 60:02d}"
print(pd.DataFrame({"datum": t.date.dt.strftime("%d.%m."), "seite": t.side.map({1: "Long", -1: "Short"}),
                    "ein": t.e.map(clock), "einstieg": t.entry.round(0),
                    "aus": [clock(m) if m < R.N - 1 else "16:00" for m in t.x],
                    "ausstieg": t.exit.round(0), "MNQ_$": (t.net * MNQ).round(0)}).to_string(index=False))
days = D.dates[(D.dates >= START) & (D.dates <= END)]
print(len(days), "Tage,", len(t), "Trades,", (t.net > 0).sum(), "Gewinner, Summe", round(t.net.sum() * MNQ), "$ | ohne 20.11.:",
      round(t[t.date != "2026-11-20"].net.sum() * MNQ), "$")

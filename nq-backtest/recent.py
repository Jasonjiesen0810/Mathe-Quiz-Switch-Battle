"""Noise Area mit unveränderten Regeln auf aktuellen Kursen (OANDA NAS100 CFD, 1 Minute).

    python recent.py    -> Datenvergleich 2022, Trades 12.11.-11.12.2026, Grafiken in results/

Dateien nach data_oanda/ laden: https://huggingface.co/datasets/bunqi/OANDA_NAS100USD_US-Nas-100
(Ordner 1/, Monate 2022-06 bis 2022-12 und 2026-10 bis 2026-12, Name nur "<von>_to_<bis>.parquet").
Dazu data_mt5/ wie in replicate.py beschrieben.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from research import HERE, LOOKBACK, N, Data, frame, load, noise_area, rolling_prev

START, END = "2026-11-12", "2026-12-11"
MNQ = 2.0                 # Dollar je Punkt
MNQ_COMMISSION = 0.75     # Punkte hin und zurück (1,50 $), dazu 2 Ticks Slippage je Order


def gap_day(df, day):
    """Fehlt ein Tag bei OANDA ganz (30.11.), kommen Zone und Vortagesschluss aus der MT5-Quelle:
    5-Minuten-Kerzen auf Minuten verteilt, um den üblichen Kursabstand beider Quellen verschoben."""
    m = pd.concat([pd.read_parquet(f) for f in sorted((HERE / "data_mt5").glob("*.parquet"))])
    last = m.assign(time=m.time + 240).merge(df, on="time", suffixes=("_m", "_o")).tail(500)
    shift = (last.close_o - last.close_m).median()
    a = int(pd.Timestamp(f"{day} 09:30", tz="America/New_York").timestamp())
    m = m[(m.time >= a) & (m.time < a + N * 60)]
    out = []
    for k in range(5):
        x = m.copy()
        x["time"] += 60 * k
        x["volume"] = x.volume / 5
        if k < 4:
            x["close"] = x.open
        out.append(x)
    x = pd.concat(out)
    x[["open", "high", "low", "close"]] += shift
    return pd.concat([df, x[df.columns]]).sort_values("time")


def load_oanda(pattern, missing_day=None):
    df = pd.concat([pd.read_parquet(f) for f in sorted((HERE / "data_oanda").glob(pattern))])
    if missing_day:
        df = gap_day(df, missing_day)
    df = df.drop_duplicates("time")
    ts = pd.to_datetime(df.time, unit="s", utc=True).dt.tz_convert("America/New_York")
    df["i"] = ts.dt.hour * 60 + ts.dt.minute - 570
    df["d"] = ts.dt.tz_localize(None).dt.normalize()
    df = df[(df.i >= 0) & (df.i < N) & (df.d.dt.weekday < 5)]
    piv = {k: df.pivot(index="d", columns="i", values=k).reindex(columns=range(N))
           for k in ("open", "high", "low", "close", "volume")}
    n = piv["close"].notna().sum(axis=1)
    for k in ("open", "high", "low", "close"):   # fehlt nur die 9:30-Kerze, gilt der 9:31-Kurs
        piv[k][0] = piv[k][0].fillna(piv["open"][1])
    ok = (n >= N - 5) & piv["open"][0].notna()
    print("Ausgelassene Tage (verkürzt/lückenhaft):", {str(d.date()): int(k) for d, k in n[~ok].items()})
    c = piv["close"][ok].ffill(axis=1)
    f = lambda k: piv[k][ok].fillna(c).to_numpy(float)
    return Data(c.index, f("open"), f("high"), f("low"), c.to_numpy(float),
                piv["volume"][ok].fillna(0).to_numpy(float))


def levels(D):
    sigma = rolling_prev(np.abs(D.c / D.o[:, :1] - 1))
    prev = np.r_[np.nan, D.c[:-1, -1]]
    hi, lo = np.fmax(D.o[:, 0], prev), np.fmin(D.o[:, 0], prev)
    return hi[:, None] * (1 + sigma), lo[:, None] * (1 - sigma)


def clock(m):
    return f"{(570 + m) // 60:02d}:{(570 + m) % 60:02d}"


def draw(ax, D, up, dn, t, d):
    x = np.arange(N)
    ax.fill_between(x, dn[d], up[d], color="#e2e8f0", label="Zone (normale Schwankung)")
    ax.plot(x, D.c[d], color="#0f172a", lw=1, label="Kurs")
    ax.plot(x, D.vwap[d], color="#f59e0b", lw=1, label="VWAP")
    for r in t[t.d == d].itertuples():
        col = "#16a34a" if r.usd > 0 else "#dc2626"
        ax.plot([r.e, r.x], [r.entry, r.exit], color=col, lw=2)
        ax.scatter([r.e], [r.entry], marker="^" if r.side == 1 else "v", color=col, s=45, zorder=3)
        ax.scatter([r.x], [r.exit], marker="x", color=col, s=40, zorder=3)
    ax.set_xticks([0, 90, 210, 330], ["9:30", "11:00", "13:00", "15:00"])
    ax.spines[["top", "right"]].set_visible(False)


def main():
    # 1) Liefert der CFD dieselben Trades wie der Future? Nur im Entwicklungszeitraum geprüft.
    A, B = load(), load_oanda("2022-*.parquet")
    a, b = frame(A, noise_area(A)), frame(B, noise_area(B))
    lo, hi = B.dates[LOOKBACK], B.dates[-1]
    common = A.dates.intersection(B.dates)
    a, b = (t[t.date.between(lo, hi) & t.date.isin(common)] for t in (a, b))
    j = a.merge(b, on=["date", "e", "side"], suffixes=("_nq", "_cfd"))
    day = pd.concat([a.groupby("date").gross.sum(), b.groupby("date").gross.sum()], axis=1, sort=True).fillna(0)
    print(f"2. Halbjahr 2022: NQ {len(a)} Trades, CFD {len(b)}, identischer Einstieg {len(j)}; "
          f"brutto {a.gross.sum():.0f} vs {b.gross.sum():.0f} Punkte; "
          f"Korrelation der Tagesergebnisse {day.corr().iloc[0, 1]:.2f}\n")

    # 2) Letzter Monat
    D = load_oanda("2026-*.parquet", missing_day="2026-11-30")
    up, dn = levels(D)
    t = frame(D, noise_area(D), commission=MNQ_COMMISSION)
    t["usd"] = t.net * MNQ
    t = t[t.date.between(START, END)].reset_index(drop=True)
    s = t.e - 1   # Signalkerze
    t["stop"] = [max(up[d, m], D.vwap[d, m]) if k == 1 else min(dn[d, m], D.vwap[d, m])
                 for d, m, k in zip(t.d, s, t.side)]
    out = pd.DataFrame({"datum": t.date.dt.strftime("%d.%m."), "seite": t.side.map({1: "Long", -1: "Short"}),
                        "ein_NY": t.e.map(clock), "einstieg": t.entry.round(1), "stop_start": t.stop.round(1),
                        "aus_NY": [clock(m) if m < N - 1 else "16:00" for m in t.x],
                        "ausstieg": t.exit.round(1), "punkte_netto": t.net.round(1), "MNQ_$": t.usd.round(0)})
    print(out.to_string())
    days = D.dates[(D.dates >= START) & (D.dates <= END)]
    r = t.groupby("date").usd.sum().reindex(days, fill_value=0)
    eq = np.r_[0, r.cumsum()]
    print(f"\n{len(days)} Tage, {len(t)} Trades, {(t.usd > 0).sum()} Gewinner | Summe {t.usd.sum():.0f} $ je MNQ "
          f"| brutto {t.gross.sum() * MNQ:.0f} $ | bester Tag {r.max():.0f}, schlechtester {r.min():.0f}, "
          f"größter Rückgang {(np.maximum.accumulate(eq) - eq).max():.0f} $ | t-Wert {r.mean() / r.std() * len(r) ** .5:.2f}")
    top = r.idxmax()
    print(f"ohne den besten Tag ({top:%d.%m.}): {r.drop(top).sum():.0f} $")
    print(f"NAS100 im Zeitraum: {D.o[D.dates == days[0]][0, 0]:.0f} -> {D.c[D.dates == days[-1]][0, -1]:.0f}")
    out.to_csv(HERE / "results" / "letzter_monat.csv", index=False)

    # 3) Alle Tage zeigen, nicht nur die guten
    idx = [D.dates.get_loc(x) for x in days]
    rows = -(-len(idx) // 4)
    fig, axs = plt.subplots(rows, 4, figsize=(16, 3 * rows))
    for ax in axs.flat[len(idx):]:
        ax.set_visible(False)
    for ax, d in zip(axs.flat, idx):
        draw(ax, D, up, dn, t, d)
        ax.set_title(f"{D.dates[d]:%d.%m.}: {r[D.dates[d]]:+.0f} $", fontsize=11)
        ax.tick_params(labelsize=8)
    fig.tight_layout(); fig.savefig(HERE / "results" / "letzter_monat.png", dpi=110)

    fig, axs = plt.subplots(1, 2, figsize=(15, 5.5))
    for ax, day, name in ((axs[0], r.idxmax(), "Bester Tag"), (axs[1], r.idxmin(), "Schlechtester Tag")):
        draw(ax, D, up, dn, t, D.dates.get_loc(day))
        ax.set_title(f"{name}: {day:%d.%m.%Y}, {r[day]:+.0f} $ mit 1 MNQ")
        ax.set_xlabel("New Yorker Zeit")
    axs[0].legend(frameon=False)
    fig.tight_layout(); fig.savefig(HERE / "results" / "beispiel_trades.png", dpi=140)


if __name__ == "__main__":
    main()

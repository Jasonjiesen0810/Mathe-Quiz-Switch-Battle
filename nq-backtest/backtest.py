"""python backtest.py  -> Kennzahlen, results/trades.csv und results/equity.png"""
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from strategy import Params, load_days, random_benchmark, run

HERE = Path(__file__).parent


def summary(t):
    if t.empty:
        return dict(trades=0)
    r = t.r.to_numpy()
    boot = np.random.default_rng(0).choice(r, (5000, len(r))).mean(axis=1)
    eq = np.concatenate([[0], r.cumsum()])
    loss = -r[r < 0].sum()
    return {"trades": len(r), "treffer_%": 100 * (r > 0).mean(), "avg_R": r.mean(),
            "avg_R_brutto": t.gross_r.mean(), "KI_von": np.quantile(boot, .025),
            "KI_bis": np.quantile(boot, .975), "summe_R": r.sum(),
            "profitfaktor": r[r > 0].sum() / loss if loss else np.nan,
            "max_DD_R": (np.maximum.accumulate(eq) - eq).max()}


def table(groups):
    print(pd.DataFrame({k: summary(v) for k, v in groups.items()}).T.round(3).to_string())


def main():
    days = load_days(HERE / "data")
    base = Params()
    t = run(days, base)
    year = pd.to_datetime(t.date).dt.year
    print(f"{len(days)} Handelstage, {days[0].date} bis {days[-1].date}\n")
    table({"gesamt": t, "long": t[t.side == 1], "short": t[t.side == -1],
           "2015-2022": t[year < 2023], "2023-2025": t[year >= 2023]})
    print("\nAusstiege:", t.reason.value_counts().to_dict(),
          "| Risiko in Punkten, Median:", round(t.risk.median(), 1))
    print("\nPro Jahr"); table({y: g for y, g in t.groupby(year)})

    rnd = random_benchmark(days, t, base)
    print(f"\nZufallseinstiege: Ø {rnd.mean():.3f} R, 95 % der Läufe zwischen "
          f"{np.quantile(rnd, .025):.3f} und {np.quantile(rnd, .975):.3f}. "
          f"Anteil der Läufe mindestens so gut wie die Strategie: {(rnd >= t.r.mean()).mean():.1%}")

    print("\nVarianten (nur Robustheit, NICHT zum Auswählen der besten)")
    table({
        "basis": t,
        "ohne Kosten": run(days, replace(base, slippage=0, commission=0)),
        "MNQ-Gebühr (0,75 P.)": run(days, replace(base, commission=0.75)),
        "Ziel 1R": run(days, replace(base, target_r=1)),
        "Ziel 1,5R": run(days, replace(base, target_r=1.5)),
        "Ziel 3R": run(days, replace(base, target_r=3)),
        "London 2-5 Uhr": run(days, replace(base, london_start=120, london_end=300)),
        "Reclaim 10 min": run(days, replace(base, reclaim_bars=2)),
        "Reclaim 30 min": run(days, replace(base, reclaim_bars=6)),
        "nur Sweep, ohne FVG": run(days, replace(base, require_fvg=False)),
    })

    out = HERE / "results"
    out.mkdir(exist_ok=True)
    t.drop(columns="day_idx").round(4).to_csv(out / "trades.csv", index=False)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 5))
    x = pd.to_datetime(t.date)
    ax.plot(x, t.r.cumsum(), color="#2563eb", label="nach Kosten")
    ax.plot(x, t.gross_r.cumsum(), color="#94a3b8", label="ohne Kommission (mit Slippage)")
    ax.axhline(0, color="black", lw=.8)
    ax.set(title="Sweep + FVG auf NQ: aufsummiertes Ergebnis", ylabel="R (1 R = Risiko pro Trade)")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "equity.png", dpi=160)


if __name__ == "__main__":
    main()

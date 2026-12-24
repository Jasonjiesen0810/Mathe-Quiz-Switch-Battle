"""Fester Stop-Loss für noise_area, ausschließlich 2015-2022.

Stop-Abstand = k x durchschnittliche Tagesspanne (Hoch-Tief 9:30-16:00) der letzten 14 Tage.
VORAB festgelegte Auswahl: kleinstes k, dessen t-Wert mindestens 90 % des Werts ohne Stop erreicht.
Nach einem Stop ist bis zur nächsten 30-Minuten-Prüfung Pause, danach gilt wieder das normale Signal.
"""
import numpy as np

from research import LOOKBACK, N, SPLIT, frame, load, noise_area, rolling_prev, show, stats


def vwap30(D):
    """VWAP nur aus 30-Minuten-Kerzen, so wie ihn das TradingView-Skript berechnet."""
    d = len(D.c)
    h, l, v = (x.reshape(d, -1, 30) for x in (D.h, D.l, D.v))
    v = v.sum(2)
    tp = (h.max(2) + l.min(2) + D.c[:, 29::30]) / 3
    return np.repeat((tp * v).cumsum(1) / np.maximum(v.cumsum(1), 1), 30, axis=1)


def noise_area_stop(D, k=None, vwap=None, step=30):
    vwap = D.vwap if vwap is None else vwap
    sigma = rolling_prev(np.abs(D.c / D.o[:, :1] - 1))
    dist = rolling_prev(D.h.max(1) - D.l.min(1))[:, 0] * (k or np.inf)
    out = []
    for d in range(LOOKBACK, len(D.c)):
        hi, lo = max(D.o[d, 0], D.c[d - 1, -1]), min(D.o[d, 0], D.c[d - 1, -1])
        pos = 0
        for m in range(step - 1, N - 1, step):
            px = D.c[d, m]
            top, bot = max(hi * (1 + sigma[d, m]), vwap[d, m]), min(lo * (1 - sigma[d, m]), vwap[d, m])
            want = 1 if px > top else -1 if px < bot else 0
            if want != pos:
                if pos:
                    out.append((d, e, m + 1, pos, entry, D.o[d, m + 1]))
                pos, e, entry = want, m + 1, D.o[d, m + 1]
            if pos:
                stop = entry - pos * dist[d]
                a, b = m + 1, min(m + 1 + step, N)
                hit = np.nonzero(D.l[d, a:b] <= stop if pos == 1 else D.h[d, a:b] >= stop)[0]
                if len(hit):
                    x = a + hit[0]
                    px = min(stop, D.o[d, x]) if pos == 1 else max(stop, D.o[d, x])
                    out.append((d, e, x, pos, entry, px))
                    pos = 0
        if pos:
            out.append((d, e, N - 1, pos, entry, D.c[d, -1]))
    return out


def main():
    D = load()
    dev = np.asarray(D.dates < SPLIT)
    assert noise_area_stop(D) == noise_area(D), "ohne Stop muss exakt die Basis herauskommen"

    def row(commission=0.225, slip=0.5, **kw):
        t = frame(D, noise_area_stop(D, **kw), slip=slip, commission=commission)
        s = stats(D, t, dev)
        t = t[t.date < SPLIT]
        s["schlecht._Trade_%"] = 100 * t.ret.min()
        s["schlecht._Tag_%"] = 100 * t.groupby("date").ret.sum().min()
        return {x: s[x] for x in ("trades", "treffer_%", "rendite_%/J", "sharpe", "t_netto", "max_DD_%",
                                  "jahre_plus", "schlecht._Trade_%", "schlecht._Tag_%")}

    ks = (0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0)
    for name, cost in (("NQ-Kosten", {}), ("MNQ-Kosten (0,75 P.)", dict(commission=0.75)),
                       ("MNQ-Kosten, 4 Ticks Slippage", dict(commission=0.75, slip=1.0))):
        rows = {"ohne Stop": row(**cost)} | {f"k={k}": row(k=k, **cost) for k in ks}
        need = 0.9 * rows["ohne Stop"]["t_netto"]
        pick = next((k for k in ks if rows[f"k={k}"]["t_netto"] >= need), None)
        print(f"\n== {name}: nötiger t-Wert {need:.2f} -> Regel wählt k={pick}")
        show(rows)
    print("\nWie im TradingView-Skript (VWAP aus 30-Minuten-Kerzen), MNQ-Kosten:")
    show({f"k={k}": row(k=k, vwap=vwap30(D), commission=0.75) for k in (0.1, 0.15, 0.2)})


if __name__ == "__main__":
    main()

# Backtest: Liquidity Sweep + FVG auf NQ

    pip install -r requirements.txt
    python download_data.py   # ca. 50 MB, 1-Minuten-Daten 2015 bis Juli 2025
    python backtest.py        # Kennzahlen, results/trades.csv, results/equity.png
    python -m pytest          # Tests

## Regeln (Long, Short gespiegelt, New Yorker Zeit)

1. London-Tief = tiefster Kurs von 03:00 bis 09:30.
2. Zwischen 09:30 und 11:00 fällt der Kurs erstmals darunter (Sweep).
3. Eine 5-Minuten-Kerze schließt innerhalb von 15 Minuten wieder darüber.
4. Ein bullisches 5-Minuten-FVG entsteht, spätestens 2 Kerzen nach dem Reclaim.
5. Limit-Order an der Oberkante des FVG, gültig bis 12:00.
6. Stop 1 Tick unter dem Sweep-Tief, Ziel 2R, Ausstieg spätestens 15:55.

Höchstens ein Long und ein Short pro Tag, nie gleichzeitig.

## Annahmen

- Kosten: 4,50 $ Kommission je NQ-Kontrakt (hin und zurück), 2 Ticks Slippage bei Stop und Zeitausstieg.
- Limits gelten erst als gefüllt, wenn der Kurs einen Tick hindurch handelt.
- Treffen Stop und Ziel dieselbe Minute, zählt der Stop.
- Kursdaten: [mdelcristo/NQ-F_1min_OHLCV_Parquet](https://huggingface.co/datasets/mdelcristo/NQ-F_1min_OHLCV_Parquet),
  MIT-Lizenz, ohne Angabe der Originalquelle. Kein offizieller CME-Datensatz.

Alle Parameter stehen in `Params` in `strategy.py`. Wer viele Varianten testet und die beste
nimmt, betreibt Overfitting.

## Strategievergleich (`research.py`)

Sechs Intraday-Strategien mit festen Regeln, entwickelt nur auf 2015 bis 2022. Die Hürde
(t-Wert >= 2,4 nach Kosten und mindestens 6 von 8 Jahren positiv) stand vor dem ersten Lauf fest.
Ergebnis: keine besteht. `noise_area` verfehlt sie knapp (t = 2,36; 7 von 8 Jahren positiv).
Der Zeitraum 2023 bis 2025 wurde für diese Strategien nicht angesehen.
`robustness.py` prüft die Stabilität von `noise_area`, ebenfalls nur bis 2022.

## Letzter Monat (`recent.py`, Gegenprobe `replicate.py`)

`noise_area` mit unveränderten Regeln vom 12.11. bis 11.12.2026 auf dem CFD NAS100 statt auf NQ.
17 Trades, +1.653 $ je MNQ nach Kosten; ohne den 20.11. wären es -148 $. Ein Monat ist kein Beleg.
Lücken in den Daten: 26. und 27.11. (Feiertag, verkürzt) entfallen, der 30.11. stammt aus der zweiten Quelle.

## Stop-Loss und TradingView-Skript (`stops.py`, `noise_area.pine`)

Vorab festgelegt: engster Stop, der mindestens 90 % des t-Werts ohne Stop erhält (nur 2015 bis 2022).
Mit NQ-Kosten ergibt das k = 0,10, mit MNQ-Kosten k = 0,15. Verwendet wird 0,15, weil MNQ gehandelt werden soll.
Der Stop begrenzt den einzelnen Trade, nicht den Tag: Nach einem Stop kann es neue Einstiege geben.

`noise_area.pine` wurde in der Pine-Laufzeit PineTS mit NQ-Daten 2022 geprüft: 283 von 283 Einstiegen
gleich wie in Python, 282 Ausstiege auf 4 Punkte genau. In TradingView selbst wurde es nicht getestet.

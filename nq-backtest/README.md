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

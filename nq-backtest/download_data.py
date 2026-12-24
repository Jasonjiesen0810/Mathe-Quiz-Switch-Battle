"""Lädt NQ-1-Minuten-Daten (2015 bis Juli 2025, MIT-Lizenz) von Hugging Face nach data/."""
from pathlib import Path
from urllib.request import urlretrieve

URL = "https://huggingface.co/datasets/mdelcristo/NQ-F_1min_OHLCV_Parquet/resolve/main/"

if __name__ == "__main__":
    out = Path(__file__).parent / "data"
    out.mkdir(exist_ok=True)
    for year in range(2015, 2026):
        name = f"NQ_1min_{year}.parquet"
        if not (out / name).exists():
            print("lade", name)
            urlretrieve(URL + name, out / name)

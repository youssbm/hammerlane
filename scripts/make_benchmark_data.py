"""Make data/benchmark again from the federal source files.

Run this from the repository root. It downloads the source files to data/raw if they are not there:

    python scripts/make_benchmark_data.py
"""

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hammerlane import data, included
from hammerlane.features import build_dataset, load_sources

MONTH, DIGIT = "2020-09", 7
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "benchmark"


def main():
    sources = load_sources(MONTH, RAW, DIGIT)
    carriers = build_dataset(MONTH, RAW, DIGIT, folder=None).X.index
    fetched = RAW / f"crash_records_{sources.as_of:%Y%m%d}_5y_digit{DIGIT}.csv"
    meta = {
        "month": MONTH,
        "digit": DIGIT,
        "crash_file_fetched": dt.date.fromtimestamp(fetched.stat().st_mtime).isoformat(),
        "source_sha256": {name: data.sha256(RAW / name) for name in data.file_names(MONTH)},
    }
    included.export(sources, carriers, OUT, meta)

    # The complete table, for users who only want the data.
    table = build_dataset(MONTH, RAW, DIGIT, folder=OUT)
    frame = table.X.join(table.y).rename_axis("carrier_id").reset_index()
    frame.to_csv(
        OUT / "feature_table.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
        lineterminator="\n",
    )
    for path in sorted(OUT.glob("*.gz")):
        print(f"{path.name:28s} {path.stat().st_size / 1024:8.0f} KB")


if __name__ == "__main__":
    main()

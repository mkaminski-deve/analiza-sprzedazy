"""Command line entry point.

Usage:
    python -m analiza data/sprzedaz_raw.csv --out raport
"""

import argparse
from pathlib import Path

from .cleaning import clean, load_raw
from .report import build_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean a sales CSV export and build an Excel report.")
    parser.add_argument("csv", type=Path, help="raw CSV export (semicolon separated)")
    parser.add_argument("--out", type=Path, default=Path("raport"), help="output folder")
    args = parser.parse_args()

    raw = load_raw(args.csv)
    df, cleaning = clean(raw)
    excel = build_report(df, cleaning, args.out)

    print(cleaning.as_table().to_string(index=False))
    print(f"\nRaport zapisany: {excel}")


if __name__ == "__main__":
    main()

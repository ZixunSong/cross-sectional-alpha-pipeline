#!/usr/bin/env python3
"""CLI wrapper for the data-ingestion script.

Usage (from the repository root):

    python3 scripts/ingest_prices.py --tickers AAPL,MSFT --start 2024-01-01 --end 2024-01-31

The database is written under data/ by default, which is gitignored.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from alpha_pipeline.ingest import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())

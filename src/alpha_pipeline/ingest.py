"""Download free public daily prices into a local SQLite database.

This is infrastructure only. It does not construct factors, fit models, or
run a backtest.

Source
------
Daily bars are requested from Yahoo Finance's public chart endpoint
(query1.finance.yahoo.com, v8 chart API), which was verified to return
JSON price history from this environment without an API key. Coverage,
adjustments, and completeness are those of a free public source and are
not equivalent to a paid market-data vendor.

Universe
--------
The default ticker list is a *convenience sample* of currently listed
US large-cap symbols. It is **not** a point-in-time index membership
list. Using today's constituents (or any list chosen with hindsight)
introduces survivorship bias if the series are then treated as a
historical investment universe. Replace this list with a point-in-time
membership table before any research evaluation.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

# Default *convenience sample* only — not a historical index.
# These names were listed at the time the scaffold was written.
DEFAULT_UNIVERSE_NAME = "sample_us_large_cap_current"
DEFAULT_TICKERS: tuple[str, ...] = (
    "AAPL",
    "MSFT",
    "GOOGL",
    "JPM",
    "XOM",
)

YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
DEFAULT_USER_AGENT = (
    "cross-sectional-alpha-pipeline/0.0.1 "
    "(personal research scaffold; +https://github.com/ZixunSong/cross-sectional-alpha-pipeline)"
)
SOURCE_NAME = "yahoo_finance_chart_v8"

SCHEMA_FILENAME = "schema.sql"


def _repo_root() -> Path:
    """Return the repository root (two levels above this package file)."""
    return Path(__file__).resolve().parents[2]


def default_schema_path() -> Path:
    return _repo_root() / "sql" / "schema.sql"


def default_db_path() -> Path:
    return _repo_root() / "data" / "prices.db"


def apply_schema(conn: sqlite3.Connection, schema_path: Path | None = None) -> None:
    """Create tables from ``sql/schema.sql`` if they do not already exist."""
    path = schema_path or default_schema_path()
    sql = path.read_text(encoding="utf-8")
    conn.executescript(sql)
    conn.commit()


def _parse_iso_date(value: str) -> date:
    return date.fromisoformat(value)


def _date_to_unix_utc(d: date) -> int:
    return int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp())


def _session_date(ts: int, gmt_offset: int) -> str:
    """Convert a bar timestamp plus exchange gmtoffset to a YYYY-MM-DD date."""
    return datetime.fromtimestamp(ts + gmt_offset, tz=timezone.utc).date().isoformat()


def fetch_yahoo_daily_bars(
    ticker: str,
    start: date,
    end: date,
    *,
    user_agent: str = DEFAULT_USER_AGENT,
    timeout: int = 30,
) -> tuple[list[dict], dict]:
    """Fetch daily OHLCV bars for one ticker from the Yahoo chart API.

    ``end`` is treated as an inclusive calendar date. Empty or delisted
    periods may return no bars; that is reported to the caller rather than
    invented.

    Returns:
        A list of bar dicts and the response ``meta`` object.
    """
    # Yahoo's period2 is exclusive in practice; add one day so ``end`` is kept.
    period1 = _date_to_unix_utc(start)
    period2 = _date_to_unix_utc(end) + 24 * 60 * 60
    query = urllib.parse.urlencode(
        {
            "interval": "1d",
            "period1": str(period1),
            "period2": str(period2),
            "events": "div|split",
            "includeAdjustedClose": "true",
        }
    )
    url = f"{YAHOO_CHART_URL.format(ticker=urllib.parse.quote(ticker))}?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": user_agent})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"Yahoo chart request failed for {ticker}: HTTP {exc.code}"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Yahoo chart request failed for {ticker}: {exc}") from exc

    chart = payload.get("chart") or {}
    if chart.get("error"):
        raise RuntimeError(f"Yahoo chart error for {ticker}: {chart['error']}")
    results = chart.get("result") or []
    if not results:
        return [], {}

    result = results[0]
    meta = result.get("meta") or {}
    timestamps = result.get("timestamp") or []
    indicators = result.get("indicators") or {}
    quote_list = indicators.get("quote") or [{}]
    quote = quote_list[0] if quote_list else {}
    adj_list = indicators.get("adjclose") or [{}]
    adj = (adj_list[0] if adj_list else {}).get("adjclose") or []
    gmt_offset = int(meta.get("gmtoffset") or 0)

    opens = quote.get("open") or [None] * len(timestamps)
    highs = quote.get("high") or [None] * len(timestamps)
    lows = quote.get("low") or [None] * len(timestamps)
    closes = quote.get("close") or [None] * len(timestamps)
    volumes = quote.get("volume") or [None] * len(timestamps)

    bars: list[dict] = []
    for i, ts in enumerate(timestamps):
        close = closes[i] if i < len(closes) else None
        if close is None and (i >= len(opens) or opens[i] is None):
            # Skip empty placeholder sessions with no OHLC.
            continue
        bars.append(
            {
                "ticker": ticker,
                "date": _session_date(int(ts), gmt_offset),
                "open": opens[i] if i < len(opens) else None,
                "high": highs[i] if i < len(highs) else None,
                "low": lows[i] if i < len(lows) else None,
                "close": close,
                "adj_close": adj[i] if i < len(adj) else None,
                "volume": volumes[i] if i < len(volumes) else None,
                "currency": meta.get("currency"),
                "source": SOURCE_NAME,
            }
        )
    return bars, meta


def upsert_bars(
    conn: sqlite3.Connection,
    bars: Sequence[dict],
    *,
    ingested_at: str,
) -> int:
    """Insert or replace price rows. Returns the number of rows written."""
    if not bars:
        return 0
    rows = [
        (
            bar["ticker"],
            bar["date"],
            bar["open"],
            bar["high"],
            bar["low"],
            bar["close"],
            bar["adj_close"],
            bar["volume"],
            bar["currency"],
            bar["source"],
            ingested_at,
        )
        for bar in bars
    ]
    conn.executemany(
        """
        INSERT OR REPLACE INTO prices (
            ticker, date, open, high, low, close, adj_close, volume,
            currency, source, ingested_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    return len(rows)


def ingest_tickers(
    conn: sqlite3.Connection,
    tickers: Iterable[str],
    start: date,
    end: date,
    *,
    pause_seconds: float = 0.4,
    universe_name: str = DEFAULT_UNIVERSE_NAME,
) -> dict:
    """Download bars for each ticker and write them to ``prices``.

    A short pause is inserted between requests to avoid hammering the
    free endpoint. Failures for individual tickers are collected and do
    not silently invent prices.
    """
    apply_schema(conn)
    started_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ticker_list = [t.strip().upper() for t in tickers if t and t.strip()]
    total_rows = 0
    failures: list[str] = []
    per_ticker: dict[str, int] = {}

    for i, ticker in enumerate(ticker_list):
        ingested_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        try:
            bars, _meta = fetch_yahoo_daily_bars(ticker, start, end)
            n = upsert_bars(conn, bars, ingested_at=ingested_at)
            conn.commit()
            per_ticker[ticker] = n
            total_rows += n
            print(f"ingested {ticker}: {n} daily bars", flush=True)
        except Exception as exc:  # noqa: BLE001 — report and continue
            failures.append(f"{ticker}: {exc}")
            per_ticker[ticker] = 0
            print(f"FAILED {ticker}: {exc}", file=sys.stderr, flush=True)
        if i < len(ticker_list) - 1 and pause_seconds > 0:
            time.sleep(pause_seconds)

    finished_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    notes = "; ".join(failures) if failures else None
    conn.execute(
        """
        INSERT INTO ingest_runs (
            started_at, finished_at, source, universe_name,
            start_date, end_date, n_tickers, n_rows, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            started_at,
            finished_at,
            SOURCE_NAME,
            universe_name,
            start.isoformat(),
            end.isoformat(),
            len(ticker_list),
            total_rows,
            notes,
        ),
    )
    conn.commit()
    return {
        "n_tickers": len(ticker_list),
        "n_rows": total_rows,
        "per_ticker": per_ticker,
        "failures": failures,
        "source": SOURCE_NAME,
        "universe_name": universe_name,
        "start": start.isoformat(),
        "end": end.isoformat(),
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Download free public daily prices into a local SQLite database. "
            "The default ticker list is a convenience sample of currently "
            "listed names, not a point-in-time index."
        )
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=default_db_path(),
        help="Path to the SQLite database (default: data/prices.db)",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=default_schema_path(),
        help="Path to schema.sql",
    )
    parser.add_argument(
        "--tickers",
        type=str,
        default=",".join(DEFAULT_TICKERS),
        help="Comma-separated ticker symbols (Yahoo symbols, e.g. AAPL,MSFT)",
    )
    parser.add_argument(
        "--start",
        type=str,
        default="2024-01-01",
        help="Inclusive start date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--end",
        type=str,
        default="2024-03-31",
        help="Inclusive end date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--universe-name",
        type=str,
        default=DEFAULT_UNIVERSE_NAME,
        help="Label stored on the ingest_runs row (default: convenience sample)",
    )
    parser.add_argument(
        "--pause",
        type=float,
        default=0.4,
        help="Seconds to wait between ticker requests",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    tickers = [part for part in args.tickers.split(",") if part.strip()]
    start = _parse_iso_date(args.start)
    end = _parse_iso_date(args.end)
    if end < start:
        print("error: --end must be on or after --start", file=sys.stderr)
        return 2

    args.db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(args.db)
    try:
        apply_schema(conn, args.schema)
        summary = ingest_tickers(
            conn,
            tickers,
            start,
            end,
            pause_seconds=args.pause,
            universe_name=args.universe_name,
        )
    finally:
        conn.close()

    print(
        "done: "
        f"{summary['n_rows']} rows for {summary['n_tickers']} tickers "
        f"[{summary['start']} to {summary['end']}] "
        f"source={summary['source']} db={args.db}"
    )
    if summary["failures"]:
        print(
            f"completed with {len(summary['failures'])} ticker failure(s)",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

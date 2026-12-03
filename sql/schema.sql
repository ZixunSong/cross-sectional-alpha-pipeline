-- Schema for the cross-sectional equity alpha pipeline.
-- This file defines storage for market data used by the ingestion script.
-- Query logic for returns, factors, and evaluation is intentionally omitted.
-- The repository owner should add those queries when implementing later steps.

-- Daily price bars for one ticker on one trading date.
-- Prices are stored as provided by the free public source (see README).
-- adj_close, when present, is the source's split-and-dividend adjusted close.
-- This table alone does not represent a point-in-time investment universe.
CREATE TABLE IF NOT EXISTS prices (
    ticker      TEXT    NOT NULL,
    date        TEXT    NOT NULL,  -- ISO date, YYYY-MM-DD (exchange session date)
    open        REAL,
    high        REAL,
    low         REAL,
    close       REAL,
    adj_close   REAL,
    volume      REAL,
    currency    TEXT,
    source      TEXT    NOT NULL,
    ingested_at TEXT    NOT NULL,  -- UTC timestamp, ISO-8601
    PRIMARY KEY (ticker, date)
);

CREATE INDEX IF NOT EXISTS idx_prices_date ON prices(date);
CREATE INDEX IF NOT EXISTS idx_prices_ticker_date ON prices(ticker, date);

-- Optional metadata about each ingestion run (infrastructure only).
CREATE TABLE IF NOT EXISTS ingest_runs (
    run_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at    TEXT    NOT NULL,
    finished_at   TEXT,
    source        TEXT    NOT NULL,
    universe_name TEXT,
    start_date    TEXT,
    end_date      TEXT,
    n_tickers     INTEGER,
    n_rows        INTEGER,
    notes         TEXT
);

-- TODO (repository owner): point-in-time universe membership.
-- Example shape only — do not treat current index lists as historical members.
-- CREATE TABLE universe_membership (
--     universe    TEXT NOT NULL,
--     ticker      TEXT NOT NULL,
--     valid_from  TEXT NOT NULL,
--     valid_to    TEXT,          -- NULL = still a member at the last known date
--     PRIMARY KEY (universe, ticker, valid_from)
-- );

-- TODO (repository owner): queries for daily returns from prices
-- (log or simple returns, alignment on a trading calendar, handling of
-- missing bars, and a rule for using close vs adj_close).

-- TODO (repository owner): queries or views for lagged factor inputs,
-- so that features known at date t never include information from t+1.

-- TODO (repository owner): corporate-action / delisting event table if the
-- free price source is not sufficient for a chosen universe.

-- TODO (repository owner): any fundamentals or additional market tables
-- (volume-weighted data, industry classifications, risk-free rate, etc.).

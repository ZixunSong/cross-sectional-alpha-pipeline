# Cross-sectional equity alpha pipeline

**Status: in progress.** This repository is a planned design and project scaffold only. There are **no results yet**. Core factor, model, and backtest logic has not been written and must be implemented by the repository owner. Nothing in this repository claims that a profitable or validated strategy has been built.

This project **aims to** build a cross-sectional equity research pipeline: SQL-managed market data, factor construction, a predictive model (regularised regression and/or gradient boosting), and walk-forward out-of-sample evaluation (information coefficient, quantile portfolios, turnover, and transaction costs), with explicit checks for look-ahead bias and survivorship bias.

**Expected outcome:** a reproducible SQL-to-backtest pipeline that demonstrates walk-forward out-of-sample evaluation of factor and model signals. That is a target for the finished project, not a description of work already completed.

## Planned aims

The project aims to:

- Ingest free public daily price data into a local SQLite database with a documented schema.
- Construct lagged cross-sectional factors from that data, without using information that would not have been known at the time.
- Fit regularised regression and/or gradient boosting models that map those lagged factors to subsequent returns, training only on data available at each walk-forward step.
- Evaluate out-of-sample scores with IC, quantile portfolios, turnover, and a documented transaction-cost assumption.
- Record and check sources of look-ahead and survivorship bias, rather than leaving them implicit.

## What is implemented today

- A folder layout, this README, and a step-by-step plan in [`docs/PLAN.md`](docs/PLAN.md).
- A SQL schema in [`sql/schema.sql`](sql/schema.sql) for a `prices` table (and an ingestion-run log). Research queries are left as TODOs.
- A working data-ingestion script that downloads free public daily bars into SQLite (see below).
- Python package stubs under `src/alpha_pipeline/` for factors, models, backtesting, and evaluation. Function signatures and docstrings are in place; the bodies raise `NotImplementedError`.
- A small test skeleton, including placeholder tests that are marked skipped until the core logic exists.

## Data ingestion

The ingestion script requests daily OHLCV (and adjusted close, when provided) from Yahoo Finance's public chart API (`query1.finance.yahoo.com`, v8). That endpoint was checked from the development environment and returned JSON daily bars without an API key. **This is still free public data**, with the quality, adjustment, and coverage limits that implies.

The default ticker list is a **convenience sample of currently listed US large-cap symbols** (`AAPL`, `MSFT`, `GOOGL`, `JPM`, `XOM`). It is **not** a point-in-time index membership list. See Limitations.

From the repository root, with Python 3.10+ (standard library only):

```bash
python3 scripts/ingest_prices.py \
  --tickers AAPL,MSFT,GOOGL,JPM,XOM \
  --start 2024-01-01 \
  --end 2024-03-31 \
  --db data/prices.db
```

The database is written under `data/` by default. The `data/` directory and `*.db` files are gitignored and must not be committed.

## Repository layout

```text
docs/PLAN.md                  Step-by-step work plan
sql/schema.sql                SQLite schema and TODO notes for later queries
scripts/ingest_prices.py      CLI for the working ingestion script
src/alpha_pipeline/ingest.py  Ingestion implementation (infrastructure only)
src/alpha_pipeline/factors.py Stub — factor logic not written
src/alpha_pipeline/models.py  Stub — model logic not written
src/alpha_pipeline/backtest.py Stub — walk-forward loop not written
src/alpha_pipeline/evaluation.py Stub — IC / portfolios / costs not written
tests/                        Schema checks and skipped placeholders
requirements.txt              Ingestion currently needs no third-party packages
```

## Limitations

- **Free data.** Prices come from a free public Yahoo Finance endpoint, not from an institutional vendor. Bars can be missing, late, unadjusted, or adjusted differently from a research-grade database. Corporate actions, dividends, and delistings may be incomplete.
- **Survivorship bias.** The default universe is a list of names that are listed *today*. If those series are treated as a historical investable universe, names that failed, were taken over, or left an index earlier will be under-represented. A point-in-time membership table is required before any serious evaluation; the schema file only leaves a TODO for that table.
- **Look-ahead bias is not yet controlled in code.** The planned design is to lag features and to train only on past windows. That logic is not implemented. Until it is written and checked, no backtest output from this repository should be treated as valid.
- **No point-in-time fundamentals, industry classifications, or short-sale constraints** are included.
- **Liquidity, borrow, and trading-halt constraints** are not modelled in the scaffold.
- **No performance results.** This repository does not report IC values, portfolio returns, Sharpe ratios, or any other evaluation metric, because those steps have not been implemented and must not be invented.

## Licence and authorship

Personal research project of Zixun Song. No licence file has been added yet.

# Work plan

This is a planned sequence of work for the repository owner. It is written as roughly 12 working days, with a short buffer. Dates are not fixed; treat each "day" as a focused session.

**Status: in progress. No research results yet.** Days 3–12 are not done until the owner writes and checks the corresponding code. The scaffold already covers part of Days 1–2 (schema and a working ingestion script).

The expected outcome of the whole plan is a reproducible SQL-to-backtest pipeline that can demonstrate walk-forward out-of-sample evaluation of factor and model signals (IC, quantile portfolios, turnover, and transaction costs), with written checks for look-ahead and survivorship bias. That is a target, not a claim that the pipeline already does this.

---

## Day 1 — Inspect ingested prices and data quality

- **Goal.** Be able to explain, with evidence from the local database, what the free price source actually delivers.
- **Deliverable.** Notes (for example in `docs/notes-data-quality.md`, not committed results) on date coverage, missing bars, whether `close` and `adj_close` differ around known splits, and any currency or timezone surprises. Optional: a short SQL query list in `sql/` (the queries themselves are still the owner's to write).
- **Pitfall to check.** Do not assume every calendar day has a bar, or that `adj_close` is always present and correctly adjusted. A missing Monday is not a return of zero.

## Day 2 — Define the universe properly

- **Goal.** Stop treating the default convenience ticker list as a historical universe.
- **Deliverable.** A point-in-time membership table (see the TODO in `sql/schema.sql`) *or* a clearly documented decision to stay on a small sample with the survivorship limitation written next to every later chart. A written rule for what happens when a name is added, dropped, or delisted.
- **Pitfall to check.** Building a universe from *current* index constituents and then pulling their full price history is a classic survivorship bias. Also check listing dates: a name should not appear in the panel before it was actually tradable.

## Day 3 — Returns and a trading calendar

- **Goal.** Build a clean return series aligned to a stated calendar, with an explicit rule for `close` versus `adj_close`.
- **Deliverable.** SQL and/or Python that produces daily (or holding-period) returns for each ticker, plus a note on how missing bars and stale prices are handled.
- **Pitfall to check.** Computing returns from raw `close` across a split, or from a mix of adjusted and unadjusted prices, will distort later IC and portfolio numbers. Forward returns used as labels must start *after* the last price that was used to build the feature.

## Day 4 — Factor framework and the first lagged factor

- **Goal.** Put a single, well-documented factor into a date-by-ticker panel, lagged so that it is only used after it would have been known.
- **Deliverable.** Implementation in `src/alpha_pipeline/factors.py` for at least one factor, with a documented information timestamp and lag rule.
- **Pitfall to check.** Look-ahead: a factor that uses the close on date *t* must not be asked to forecast the same-day close-to-close return. Off-by-one errors here invalidate later evaluation.

## Day 5 — Cross-sectional processing

- **Goal.** Make factor values comparable across names on each date (for example winsorisation, z-scoring, or simple industry/size neutralisation — the owner's choice, documented).
- **Deliverable.** Additional functions in `factors.py` applied *by date* on the point-in-time universe for that date, plus a short note on why that processing was chosen.
- **Pitfall to check.** Neutralising or standardising with information from the full sample period (including the future) is another form of look-ahead. Processing must use only names that were in the universe on that date.

## Day 6 — Regularised regression in a single in-sample window

- **Goal.** Fit a regularised linear model of lagged factors to subsequent returns on one training window only, as a stepping stone — not as a finished result.
- **Deliverable.** Implementation of `fit_regularised_regression` and `predict_scores` in `src/alpha_pipeline/models.py`, with the training end date stored next to the model.
- **Pitfall to check.** Standardising features with the test-period mean or variance, or fitting with rows whose forward return was not yet known, leaks information. This day should not be reported as out-of-sample performance.

## Day 7 — Gradient boosting, same discipline

- **Goal.** Add a second model class (gradient boosting) with the same training-cut-off rule.
- **Deliverable.** Implementation of `fit_gradient_boosting` in `models.py`, and a brief comparison of *how the two models are trained* (not a table of test-set returns yet).
- **Pitfall to check.** Early stopping on the test fold, or tuning hyperparameters on the same period later used for evaluation, turns a walk-forward study into an in-sample search.

## Day 8 — Walk-forward loop

- **Goal.** Roll the training window forward and produce a single concatenated series of out-of-sample scores.
- **Deliverable.** Implementation of `run_walk_forward` in `src/alpha_pipeline/backtest.py`, with a documented fold schedule (expanding or rolling, and the embargo/gap between train and test if any).
- **Pitfall to check.** Refitting with any return that would not have been known before the test date, or reusing a model tuned on a later fold, breaks the out-of-sample claim. Overlapping labels across the train/test cut also need a written rule.

## Day 9 — Information coefficient

- **Goal.** Measure the cross-sectional relationship between out-of-sample scores and subsequent returns.
- **Deliverable.** Implementation of `information_coefficient` in `src/alpha_pipeline/evaluation.py` (Pearson and/or rank IC, stated explicitly), plus a time series and a simple summary. Do not add invented numbers to the README.
- **Pitfall to check.** Computing IC on the training window, or mixing in-sample and out-of-sample dates, will overstate the result. Also check that each date's IC uses only names with both a score and a valid forward return.

## Day 10 — Quantile portfolios

- **Goal.** Translate scores into a simple, repeatable portfolio construction rule.
- **Deliverable.** Implementation of `quantile_portfolios` (for example equal-weight quintiles or a long–short top-minus-bottom book) with recorded membership and period returns *before* costs.
- **Pitfall to check.** Including a name that was not in the point-in-time universe, or using the same-day return as if it were a next-period return, is look-ahead. Rebalancing timing (close-to-close versus a lag) must be stated.

## Day 11 — Turnover and transaction costs

- **Goal.** Show how much of the pre-cost picture survives a documented cost assumption.
- **Deliverable.** Implementation of `turnover_and_costs` in `evaluation.py`, reporting turnover and returns with and without costs, with the cost assumption written down (it will be a rough assumption on free data, not an institutional fill model).
- **Pitfall to check.** Zero-cost backtests overstate what could have been traded, especially in less liquid names. A cost that is far too low, or applied only to the closing book and not to the trades, is misleading. State that this is still an estimate.

## Day 12 — Bias review and honest write-up

- **Goal.** Re-read the pipeline as a sceptic and document remaining limitations.
- **Deliverable.** A short `docs/` note (and an updated Limitations section in the README) covering: lag rules, universe membership, delistings, any remaining use of current constituents, data-adjustment issues, and what the project still cannot claim. Still no invented metrics.
- **Pitfall to check.** The temptation to only report a good window, or to rewrite the README as if the expected outcome were already achieved. Keep the status as in progress until the work is actually done, and keep any figures clearly out-of-sample and reproducible from the database and code.

## Days 13–14 — Buffer

- **Goal.** Catch slippage from earlier days: data holes, a lag bug found late, plots, or packing the project so someone else can rerun ingestion and the later scripts from a clean checkout.
- **Deliverable.** A reproducible run recipe in the README (still without claiming finished research results if they are not actually finished), and any small fixes discovered while walking through the pipeline end to end.
- **Pitfall to check.** Do not fill the buffer by “tidying” the README with performance numbers that have not been produced, or by committing `data/` or database files.

---

When a day is finished, tick it in this file or in personal notes, and only then consider tightening the CV wording from “planned / expected” to a factual description of what the code now does.

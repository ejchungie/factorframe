# Changelog

## 0.4.0 (2026-12-08)
- `TimeFrame` members carry their column name and periods per year; `TimeFrame("month")` looks a member up by column.
- `DataProcessor` uses `TimeFrame` for period columns and merge keys, keys weeks by ISO year, and `safe_merge` rejects repeated right-side keys.
- Schemas moved from `data_definitions` to `definitions`; added macro and regime schemas. Price, macro and regime schemas enforce row uniqueness.
- Portfolio returns use the previous period's weight (no look-ahead).
- Regression composites size their blocks by periods per year, score through the last date and skip thin windows.
- Removed the `backtest` and `stresstest` packages.
- Replaced the CODEMAP and docs/ files with package READMEs and docstrings; rewrote the test suite.

## 0.3.1 (2026-12-06)
- Centralized composite-factor timeframe, delay, and memory metadata in `CompositeFactor`.
- Composite calculations now avoid mutating caller-owned DataFrames and report invalid inputs clearly.
- Regression composites now apply `standardize` and enforce `min_periods_buffer`.
- `FactorPortfolio` now propagates output-schema failures instead of printing them and returning `None`.
- Replaced deprecated pandas inplace operations in portfolio calculation.

## 0.3.0 (2026-12-06)
- Metrics now use an enum-selected strategy design with one class per metric.
- Added portfolio and ticker-level return, volatility, Sharpe ratio, drawdown, and ticker summary metrics.
- Added tests and documentation for the single-purpose metric strategies.

## 0.2.0 (2026-12-03)
- `FinancialsDataSchema` gains seven optional statement columns: `revenue`, `operating_income`, `cash`,
  `current_assets`, `current_liabilities`, `capex`, `depreciation_amortization`. Data without them still
  passes; when present they must be floats and may be empty. `generate_financial_dummy_data` fills them.

## 0.1.1 (2026-12-03)
- Docs: README user guide with a runnable quickstart, CODEMAP.md, CLAUDE.md for coding agents, and
  docstrings on every module and public class. No code changes.
- Packaging: PyPI metadata (authors, links, classifiers) and a publish workflow (tag on main → PyPI by trusted publishing).

## 0.1.0 (2026-12-03)
- First release: factors (single and composite), portfolio weighting, backtest, metrics, stress-test
  contract, data schemas and utilities.

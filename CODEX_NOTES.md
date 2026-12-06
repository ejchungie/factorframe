# Codex working notes

Reviewed `CODEMAP.md` and `README.md` on 2026-12-06. No `CODEMAP_FILES.md` is present.

- Purpose: pure pandas framework for factor calculation, composite factors, portfolio weights, backtests, and performance metrics.
- Core flow: strict input schemas → `SingleFactor`/composites → `FactorPortfolio` → `Backtest` → `Metrics`; there is no filesystem, database, or network I/O.
- Time rule: dates are UTC midnight; `factor_delay` shifts information forward by rows per ticker to prevent look-ahead.
- Change hotspots: `data_definitions/` for schema changes, `factor/` for factor semantics, `portfolio/weighting.py` for weights, and `backtest/backtest.py` for joins.
- Existing tests include documented `xfail`s in weighting/composites; do not assume a green suite means every composite behavior is complete.
- Verification: `pytest` from the root, followed by the two-stock integration pipeline.
- Detailed OO design review: [`DESIGN_REVIEW.md`](DESIGN_REVIEW.md), including prioritized weaknesses, staged improvements, and tests to add.
- Metric refactor: `metric/metric.py` now uses one common input schema, `MetricType`, and one class per scalar metric (`TotalReturns`, `AnnualizedVolatility`, `SharpeRatio`, `MaxDrawdown`).
- Design cleanup: composite factor configuration now lives in `CompositeFactor`; composite calculations are copy-safe and validate required columns. Regression options are functional, and `FactorPortfolio` no longer swallows schema errors.

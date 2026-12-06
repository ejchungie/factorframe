# factorframe code map

Read this first when changing the code; update it in the same commit when files are added, moved,
renamed or split.

## Layers

```mermaid
flowchart TD
  U["utils<br/>TimeFrame · DataProcessor"] --> D["data_definitions<br/>input schemas"]
  U --> FA["factor<br/>BaseFactor · SingleFactor · FactorSchema"]
  D --> FA
  FA --> CO["factor/composite<br/>combine factor columns"]
  U --> PO["portfolio<br/>weights per period"]
  PO --> BT["backtest<br/>weights onto prices"]
  FA --> BT
  D --> BT
  U --> ME["metric<br/>performance"]
  PO --> ST["stresstest<br/>contract only"]
```

Imports only point down this diagram; nothing in the package reads or writes files, databases or the network.

## Files (`src/factorframe/`)

| File | What it holds |
|---|---|
| `__init__.py` | package docstring |
| `utils/timeframe.py` | `TimeFrame` enum: day, week, month, quarter, year (the rebalance period) |
| `utils/data_processor.py` | `DataProcessor`: `to_utc_date`, `extract_calendar_horizons` (week/month/quarter/year columns), `safe_merge` (no row explosion), `choose_merge_timeframe`, `last_market_date` |
| `data_definitions/financials.py` | `FinancialsDataSchema` (statement fields, price, volume; seven optional statement columns) and `generate_financial_dummy_data` |
| `data_definitions/prices.py` | `PriceDataSchema`: date, ticker, price, volume |
| `data_definitions/stocks.py` | `StockSchema`: company name, ticker, GICS sector, region |
| `factor/base_factor.py` | `BaseFactor`: timeframe, factor_delay, factor_memory, calculate |
| `factor/factor_schema.py` | `FactorSchema`: date, ticker, factor (strict) |
| `factor/single_factor.py` | `SingleFactor`: validate, sort, shift by delay, then `factor_calculations` |
| `factor/composite/composite_factor.py` | `CompositeFactor` base (holds the timeframe) |
| `factor/composite/mean_composite.py` | `MeanCompositeFactor`: row mean of the factor columns |
| `factor/composite/corr_composite.py` | `CorrCompositeFactor`: columns weighted by trailing correlation with `return` |
| `factor/composite/regression_composite.py` | `RegressionCompositeFactor`: rolling linear regression on `return` |
| `portfolio/allocation_type.py` | `AllocationType`: INDEXING (all tickers) or PICKING (per `group`) |
| `portfolio/weighting.py` | `equal_weighting`, `factor_weighting`, `WeightingType` enum |
| `portfolio/base_portfolio.py` | `BasePortfolio` contract, `PortfolioSchema` (date, ticker, weight) |
| `portfolio/factor_portfolio.py` | `FactorPortfolio`: weights per year + timeframe (+ group) |
| `backtest/backtest.py` | `Backtest.execute`: validate, weight, join onto daily prices |
| `metric/metric.py` | `MetricType` strategy enum; portfolio and ticker metric strategies; `Metrics` single-strategy context; `MetricsInputSchema` |
| `stresstest/base_stresstest.py` | `BaseStressTest` contract (no implementation yet) |

## Tests (`tests/`)

| File | Covers |
|---|---|
| `integration/test_pipeline.py` | factors → portfolio → backtest → metrics on a 2-stock example; `FinancialsDataSchema` with and without the optional columns |
| `backtest/test_backtest.py` | Backtest joins and validation |
| `portfolio/test_portfolio.py`, `portfolio/test_weighting.py` | weights and grouping (one known `xfail`) |
| `factors/test_composite.py`, `factors/test_regression_composite.py` | composites (four known `xfail`) |
| `metric/test_metric.py` | metric formulas |
| `utils/test_processor.py` | calendar columns, merges, timeframe choice |

Run: `pytest` from the repo root (about 6 s).

## Where to change what

| Change | Where |
|---|---|
| A new input field | the schema in `data_definitions/`; then the factors that use it |
| A new factor | your own package: subclass `SingleFactor` (see README); public examples go in `factor/` |
| How scores become weights | `portfolio/weighting.py` (function + enum member) |
| Grouping (sector, region) | `AllocationType` and the `group` column |
| Rebalance period handling | `utils/timeframe.py`, `DataProcessor.extract_calendar_horizons`, `FactorPortfolio._weight_groups` |
| How weights meet prices | `backtest/backtest.py` |
| A new statistic | Add a strategy class and `MetricType` member in `metric/metric.py`; expose a facade alias only if compatibility requires it |

# factorframe

A small framework for equity factor research on pandas DataFrames: write a factor, turn its scores into
portfolio weights, backtest the weights on prices and measure the result. Every step checks its input
with a pandera schema, so a wrong column or type fails early with a clear message.

Status: early (0.x); the API can change between minor versions. MIT licence. Python 3.13+.

## Install

```bash
pip install factorframe
```

From source: `pip install git+https://github.com/ejchungie/factorframe.git@v0.2.0`.

## Quickstart

Runs as is on the package's dummy data:

```python
from pandas import DataFrame

from factorframe.backtest.backtest import Backtest
from factorframe.data_definitions.financials import generate_financial_dummy_data
from factorframe.factor.single_factor import SingleFactor
from factorframe.metric.metric import MetricType, Metrics
from factorframe.portfolio.allocation_type import AllocationType
from factorframe.portfolio.factor_portfolio import FactorPortfolio
from factorframe.portfolio.weighting import WeightingType
from factorframe.utils.timeframe import TimeFrame


class EquityToAssets(SingleFactor):
    """Example factor: book equity as a share of total assets."""
    name = "equity_to_assets"
    timeframe = TimeFrame.QUARTER
    factor_delay = 1     # a quarter's filing is used the next quarter
    factor_memory = 1

    def factor_calculations(self, data: DataFrame) -> DataFrame:
        data["factor"] = data["total_equity"] / data["total_assets"]
        return data.dropna(subset=["date"])[["date", "ticker", "factor"]]


financials = generate_financial_dummy_data(num_tickers=10, num_years=5)
factors = EquityToAssets().calculate(financials)
prices = financials[["date", "ticker", "price"]].assign(volume=1000)

portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.FACTOR, AllocationType.INDEXING)
result = Backtest(portfolio).execute(factors, prices)
print(Metrics(MetricType.TOTAL_RETURN, periods_per_year=4).calculate(result.dropna(subset=["weight"])))
# total return: ...
```

## How it fits together

```mermaid
flowchart LR
  F["financials<br/>(FinancialsDataSchema)"] --> SF["SingleFactor.calculate"]
  SF --> FS["factor rows<br/>date · ticker · factor"]
  FS --> C["CompositeFactor<br/>(optional: combine factors)"]
  FS --> P["FactorPortfolio.calculate<br/>weights per period"]
  C --> P
  P --> B["Backtest.execute<br/>weights joined onto daily prices"]
  PR["prices<br/>(PriceDataSchema)"] --> B
  B --> M["Metrics<br/>return · volatility · Sharpe · drawdown"]
```

| Concept | Class | In | Out |
|---|---|---|---|
| Factor | `BaseFactor`, `SingleFactor` | financial rows (date, ticker, fields) | `FactorSchema`: date, ticker, factor |
| Composite | `MeanCompositeFactor`, `CorrCompositeFactor`, `RegressionCompositeFactor` | date, ticker, one column per factor (+ `return`) | date, ticker, factor |
| Portfolio | `FactorPortfolio(timeframe, weighting, allocation)` | factor rows | `PortfolioSchema`: date, ticker, weight |
| Backtest | `Backtest(portfolio).execute(factors, prices)` | factor rows, daily prices | price rows + weight |
| Metrics | `Metrics(metric_type, risk_free_rate, periods_per_year)` | backtest output | one selected portfolio scalar or ticker `Series` metric |

Rules that hold everywhere:
- Dates are UTC timestamps at midnight (`DataProcessor.to_utc_date` makes them).
- Tickers match `^[A-Z0-9.-]+$`.
- Financial rows need date, ticker, total_equity, total_assets, total_liabilities, gross_profit (may be
  empty), net_income, operating_cash_flow, market, earnings_per_share (may be empty), price and volume.
  Optional, may be left out or empty: revenue, operating_income, cash, current_assets,
  current_liabilities, capex, depreciation_amortization.
- A rebalance period is a calendar year plus the `TimeFrame` (week, month, quarter or year). Weights are
  set once per period and apply to every price row in it.
- `factor_delay` shifts a value forward that many rows per ticker, so it is used only once it would
  have been known. Set it from when the data is published, not when it is dated.

## Extending it

- **A factor:** subclass `SingleFactor`; set `name`, `timeframe`, `factor_delay`, `factor_memory`;
  write `factor_calculations(data)` returning date, ticker, factor. For data other than financial
  statements, override the `dependency_schema` property with your own pandera schema.
- **A weighting:** write `fn(group_columns, data)` that adds a `weight` column summing to 1 per group,
  and add a member to `WeightingType`.
- **Grouped weights (e.g. per sector):** add a `group` column to the factor rows and use
  `AllocationType.PICKING`.
- **A composite:** subclass `CompositeFactor`; set `factor_delay` and `factor_memory`; write `calculate`.

## Known limits

- `RegressionCompositeFactor` steps 4 dates at a time; `standardize` and `min_periods_buffer` are not used yet.
- `TimeFrame.DAY` has no calendar column, so it cannot be a rebalance period yet.
- `FactorPortfolio.calculate` prints a schema error and returns `None` instead of raising.
- Metrics are intentionally single-purpose: select one with `MetricType` and construct one `Metrics` context per metric.
- Ticker metrics return one named `Series` value per ticker; use `TICKER_*` members of `MetricType`.
- 5 tests are marked `xfail` (composite and index-portfolio cases) until they are fixed.

## More

- [CODEMAP.md](CODEMAP.md): every file and where to change what.
- [CHANGELOG.md](CHANGELOG.md): releases.
- Desk layer on top of this (strategies, paper broker, books): [eqdesk](https://github.com/ejchungie/eqdesk).

## Docs
- [Architecture](docs/ARCHITECTURE.md): what it does, layers, data flow, how to run and test, setup, where to start
- [Class diagrams](docs/CLASSES.md): made by `class_diagrams.py` from the code

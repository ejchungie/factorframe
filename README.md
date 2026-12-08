# factorframe

A small framework for equity factor research on pandas DataFrames: write a factor, turn its scores into
portfolio weights and measure the result. Inputs are checked with pandera schemas, so a wrong column or
type fails early with a clear message.

Status: early (0.x); the API can change between minor versions. MIT licence. Python 3.13+.

## Install

```bash
pip install factorframe
```

## Quickstart

Runs as is on the package's dummy data:

```python
from pandas import DataFrame

from factorframe.definitions.financials import generate_financial_dummy_data
from factorframe.factor.single_factor import SingleFactor
from factorframe.metric.metric import MetricType, Metrics
from factorframe.portfolio.allocations import AllocationType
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

portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.FACTOR, AllocationType.INDEXING)
weights = portfolio.calculate(factors)
weights["date"] = weights["date"].dt.tz_localize("UTC")   # the portfolio's dates come back without a time zone

held = weights.merge(financials[["date", "ticker", "price"]], on=["date", "ticker"])
print(Metrics(MetricType.TOTAL_RETURN, periods_per_year=TimeFrame.QUARTER.periods_per_year).calculate(held))
```

## How it fits together

```mermaid
flowchart LR
  F["financials<br/>(FinancialsDataSchema)"] --> SF["SingleFactor.calculate"]
  SF --> FS["factor rows<br/>date · ticker · factor"]
  FS --> C["CompositeFactor<br/>(optional: combine factors)"]
  FS --> P["FactorPortfolio.calculate<br/>weights per period"]
  C --> P
  P --> M["Metrics<br/>return · volatility · Sharpe · drawdown"]
```

| Package | What it holds | Guide |
|---|---|---|
| `definitions/` | input schemas (financials, prices, stocks, macros, regimes) and `MarketTypes` | [README](src/factorframe/definitions/README.md) |
| `factor/` | `BaseFactor`, `SingleFactor`, `FactorSchema` and the composite factors | [README](src/factorframe/factor/README.md) |
| `portfolio/` | `FactorPortfolio`, `WeightingType`, `AllocationType`, `PortfolioSchema` | [README](src/factorframe/portfolio/README.md) |
| `metric/` | `Metrics`, `MetricType` and one class per metric | [README](src/factorframe/metric/README.md) |
| `utils/` | `TimeFrame` and `DataProcessor` (dates, calendar columns, merges) | [README](src/factorframe/utils/README.md) |

Rules that hold everywhere:
- Dates are UTC timestamps at midnight (`DataProcessor.to_utc_date` makes them).
- Tickers match `^[A-Z0-9.-]+$`.
- A rebalance period is the `TimeFrame`'s period: a date, an ISO week, or a calendar month, quarter or
  year (`DataProcessor.period_columns`). Weights are set once per period, and earn from the next price move.
- `factor_delay` shifts a value forward that many rows per ticker, so it is used only once it would
  have been known. Set it from when the data is published, not when it is dated.

## Develop

```bash
poetry install
pytest
```

Releases are listed in [CHANGELOG.md](CHANGELOG.md). The desk layer on top of this (strategies, brokers,
books) is [eqdesk](https://github.com/ejchungie/eqdesk).

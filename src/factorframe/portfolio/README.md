# portfolio

Turns factor rows into portfolio weights. Output is `PortfolioSchema`: `date`, `ticker`, `weight` and no
other columns.

| File | Name | What it does |
|---|---|---|
| `base_portfolio.py` | `BasePortfolio`, `PortfolioSchema` | the contract (`timeframe`, `weighting`, `allocation`, `calculate`) and its output |
| `factor_portfolio.py` | `FactorPortfolio` | weights factor rows per rebalance period and allocation group |
| `weighting.py` | `WeightingType`, `equal_weighting`, `factor_weighting` | how weights are set within a group |
| `allocations.py` | `AllocationType` | which rows share one set of weights |

```python
from factorframe.portfolio.allocations import AllocationType
from factorframe.portfolio.factor_portfolio import FactorPortfolio
from factorframe.portfolio.weighting import WeightingType
from factorframe.utils.timeframe import TimeFrame

portfolio = FactorPortfolio(TimeFrame.QUARTER, WeightingType.FACTOR, AllocationType.INDEXING)
weights = portfolio.calculate(factors)    # factors: date, ticker, factor [, group]
```

How weights are grouped: rows with the same year and the same timeframe column (e.g. the same quarter)
share one set of weights. `AllocationType.PICKING` also splits by a `group` column (e.g. a sector), so
weights sum to 1 within each group.

| Weighting | Weight |
|---|---|
| `WeightingType.EQUAL` | 1 / number of tickers in the group |
| `WeightingType.FACTOR` | the factor's percentile rank in the group, scaled to sum to 1 (long only) |

To add a weighting, write `fn(group_columns, data)` that returns `data` with a `weight` column summing to 1
per group, and add a member to `WeightingType`.

`calculate` drops rows with empty values and raises pandera's `SchemaError` if the result doesn't fit
`PortfolioSchema`.

# factor

A factor scores each ticker on each date. Every factor returns `FactorSchema` rows: `date` (UTC), `ticker`,
`factor` (float, no empty values) and no other columns.

| File | Class | What it does |
|---|---|---|
| `base_factor.py` | `BaseFactor` | the contract: `timeframe`, `factor_delay`, `factor_memory`, `calculate(data)` |
| `single_factor.py` | `SingleFactor` | a factor from one dataset; you write `factor_calculations` |
| `factor_schema.py` | `FactorSchema` | the output every factor returns |
| `composite/composite_factor.py` | `CompositeFactor` | base for combining factor columns; checks delay >= 0 and memory >= 1 |
| `composite/mean_composite.py` | `MeanCompositeFactor` | the row-by-row average of the factor columns |
| `composite/corr_composite.py` | `CorrCompositeFactor` | each column times its trailing correlation with `return`, then averaged |
| `composite/regression_composite.py` | `RegressionCompositeFactor` | a rolling linear regression of `return` on the factor columns |

## A single factor

`SingleFactor.calculate(data)` validates `data` against `dependency_schema` (`FinancialsDataSchema` by
default), sorts by ticker and date, moves each row's date forward `factor_delay` rows per ticker, calls your
`factor_calculations`, then validates the result against `FactorSchema`.

```python
from factorframe.factor.single_factor import SingleFactor
from factorframe.utils.timeframe import TimeFrame

class EquityToAssets(SingleFactor):
    name = "equity_to_assets"
    timeframe = TimeFrame.QUARTER
    factor_delay = 1
    factor_memory = 1

    def factor_calculations(self, data):
        data["factor"] = data["total_equity"] / data["total_assets"]
        return data.dropna(subset=["date"])[["date", "ticker", "factor"]]
```

The shift leaves each ticker's last `factor_delay` rows with no date; drop them in `factor_calculations`, or
`FactorSchema` will reject them.

## Composites

Input: `date`, `ticker`, one column per sub-factor and, for the correlation and regression composites, a
`return` column. Output: `date`, `ticker`, `factor`.

```python
from factorframe.factor.composite.mean_composite import MeanCompositeFactor

combined = MeanCompositeFactor(TimeFrame.QUARTER, delay=1, memory=1).calculate(sub_factors)
```

- `CorrCompositeFactor` scores each date after the first `memory` dates. A correlation counts as 0 with too
  few rows, no variance or |corr| < 0.0005.
- `RegressionCompositeFactor` refits once a year: it fits on the previous `memory` dates and scores the next
  `timeframe.periods_per_year` dates (4 for quarters), through to the last date. A block whose window has too
  few rows is skipped. `standardize` scales features first; `fit_intercept` and `min_periods_buffer` set the
  model and the minimum rows.

`delay` is stored on composites but not applied: `SingleFactor` has already shifted each sub-factor.

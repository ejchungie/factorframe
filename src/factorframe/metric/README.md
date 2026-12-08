# metric

Performance metrics, one class per metric, picked with `MetricType`.

Input (`MetricsInputSchema`): `date`, `ticker`, `price` (> 0), `weight` and optionally `benchmark`. Other
columns are allowed.

```python
from factorframe.metric.metric import MetricType, Metrics
from factorframe.utils.timeframe import TimeFrame

total = Metrics(MetricType.TOTAL_RETURN).calculate(held)
sharpe = Metrics(MetricType.SHARPE_RATIO, risk_free_rate=0.03,
                 periods_per_year=TimeFrame.QUARTER.periods_per_year).calculate(held)
```

`periods_per_year` defaults to 252 (daily rows). Set it to the data's frequency, e.g.
`TimeFrame.QUARTER.periods_per_year` for quarterly rows, or the annualized figures are off.

| MetricType | Returns |
|---|---|
| `TOTAL_RETURN` | the portfolio's compounded return |
| `ANNUALIZED_VOLATILITY` | the standard deviation of portfolio returns, annualized |
| `SHARPE_RATIO` | annualized excess return over annualized volatility |
| `MAX_DRAWDOWN` | the largest peak-to-trough fall (a negative number) |
| `TICKER_TOTAL_RETURN` | per ticker: compounded return |
| `TICKER_ANNUALIZED_VOLATILITY` | per ticker: annualized volatility |
| `TICKER_SHARPE_RATIO` | per ticker: annualized Sharpe ratio |
| `TICKER_MAX_DRAWDOWN` | per ticker: largest fall |
| `TICKER_AVERAGE_RETURN` | per ticker: average period return |
| `TICKER_AVERAGE_WEIGHT` | per ticker: average weight |

Portfolio metrics return a float; ticker metrics return a `Series` indexed by ticker. A portfolio return for a
date is the sum over tickers of the weight held on the ticker's previous row × its price change into the date.
A weight set on a date only earns from the next move, so there is no look-ahead.

# definitions

Pandera schemas for the data factorframe reads, plus one enum. Every schema coerces types, so
`Schema.validate(df)` returns a cleaned copy or raises `SchemaError`.

| File | Name | One row per | Columns |
|---|---|---|---|
| `financials.py` | `FinancialsDataSchema` | date, ticker | date (UTC), ticker, total_equity, total_assets, total_liabilities, gross_profit (may be empty), net_income, operating_cash_flow, market, earnings_per_share (may be empty), price, volume; optional: revenue, operating_income, cash, current_assets, current_liabilities, capex, depreciation_amortization |
| `prices.py` | `PriceDataSchema` | date, ticker | date (UTC), ticker, price (> 0), volume (int, >= 0) |
| `stocks.py` | `StockSchema` | ticker | company_name, ticker (unique), gics_sector, region |
| `macros.py` | `MacrosDataSchema` | year, month | year, month, market, oil, interest_rate, m2, gdp |
| `regimes.py` | `RegimesDataSchema` | year, quarter | year, quarter, market_type (`MarketTypes`), volatility |
| `markets.py` | `MarketTypes` | | `BULL`, `BEAR`, `NEUTRAL` |

`SingleFactor` validates its input against `FinancialsDataSchema` unless a factor overrides
`dependency_schema`.

`generate_financial_dummy_data(num_tickers, num_years)` builds random financial rows on every quarter start
from 1980, for tests and examples:

```python
from factorframe.definitions.financials import FinancialsDataSchema, generate_financial_dummy_data

data = FinancialsDataSchema.validate(generate_financial_dummy_data(num_tickers=5, num_years=2))
```

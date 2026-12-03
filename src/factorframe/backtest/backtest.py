"""Backtest: give each daily price row the weight its portfolio set for that rebalance period."""
from pandas import DataFrame
from factorframe.utils.data_processor import DataProcessor as dp
from factorframe.portfolio.base_portfolio import BasePortfolio
from factorframe.data_definitions.prices import PriceDataSchema
from factorframe.factor.factor_schema import FactorSchema

class Backtest:
    """Runs a portfolio over price history.

    Use: Backtest(portfolio).execute(factors, prices), then Metrics().calculate(result)."""

    def __init__(self, portfolio: BasePortfolio):
        self.portfolio = portfolio
    
    def execute(self, data: DataFrame, prices:DataFrame) -> DataFrame:
        """Weights the portfolio picks for each period, joined onto every price row of that period.

        data: factor rows (FactorSchema: date in UTC, ticker, factor).
        prices: daily prices (PriceDataSchema: date in UTC, ticker, price, volume).
        Returns the price rows with a `weight` column, joined on year + the portfolio's timeframe +
        ticker; the weight is NaN where the ticker is not held that period."""
        processed_data = FactorSchema.validate(data.sort_values("date"))
        results = self.portfolio.calculate(processed_data)
        processed_prices_data = PriceDataSchema.validate(prices.sort_values("date"))
        results = dp.extract_calendar_horizons(results).drop("date",axis=1)
        processed_prices_data = dp.extract_calendar_horizons(processed_prices_data)
        results = dp.safe_merge(processed_prices_data,results,on=["year",self.portfolio.timeframe.value.lower(),"ticker"],how="left")
        return results

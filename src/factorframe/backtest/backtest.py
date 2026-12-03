from pandas import DataFrame
from factorframe.utils.data_processor import DataProcessor as dp
from factorframe.portfolio.base_portfolio import BasePortfolio
from factorframe.data_definitions.prices import PriceDataSchema
from factorframe.factor.factor_schema import FactorSchema

class Backtest:

    def __init__(self, portfolio: BasePortfolio):
        self.portfolio = portfolio
    
    def execute(self, data: DataFrame, prices:DataFrame) -> DataFrame:
        processed_data = FactorSchema.validate(data.sort_values("date"))
        results = self.portfolio.calculate(processed_data)
        processed_prices_data = PriceDataSchema.validate(prices.sort_values("date"))
        results = dp.extract_calendar_horizons(results).drop("date",axis=1)
        processed_prices_data = dp.extract_calendar_horizons(processed_prices_data)
        results = dp.safe_merge(processed_prices_data,results,on=["year",self.portfolio.timeframe.value.lower(),"ticker"],how="left")
        return results

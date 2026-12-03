"""FactorPortfolio: turns factor rows into portfolio weights per rebalance period."""
from abc import ABC, abstractmethod
from pandas import DataFrame
from factorframe.utils.data_processor import DataProcessor as dp
from factorframe.utils.timeframe import TimeFrame
from factorframe.portfolio.weighting import WeightingType
from factorframe.portfolio.base_portfolio import BasePortfolio, PortfolioSchema
from factorframe.portfolio.allocation_type import AllocationType

class FactorPortfolio(BasePortfolio):
    """
    Weights factor rows: rows of one rebalance period (year + timeframe) and allocation group share
    one set of weights, computed by the weighting.
    """
    
    def __init__(
        self, 
        timeframe: TimeFrame, 
        weighting: WeightingType,
        allocation: AllocationType
    ) -> None:
        self._timeframe = timeframe
        self._weighting = weighting
        self._allocation = allocation
            
    @property
    def timeframe(self) -> TimeFrame:
        """Returns the operational timeframe for the portfolio."""
        return self._timeframe
    
    @property
    def weighting(self) -> WeightingType:
        """Returns the asset weighting strategy type used."""
        return self._weighting

    @property
    def allocation(self) -> AllocationType:
        """Returns how rows are grouped for weighting (AllocationType)."""
        return self._allocation
    
    def _weight_groups(self) -> list:
        """A rebalance period: the same year + timeframe that Backtest joins on, not the exact date,
        so a stock whose first trading day in the period is late is not weighted on its own."""
        others = [col for col in self._allocation.columns if col != "date"]
        return ["year", self._timeframe.value, *others]

    def calculate(self, data:DataFrame) -> DataFrame:
        """Factor rows (date, ticker, factor [, group]) to weights per period and allocation group.

        Returns PortfolioSchema rows. If the result fails the schema, prints the error and returns None."""
        result = self.weighting.calculate(self._weight_groups(), dp.extract_calendar_horizons(data))
        drops = [col for col in result.columns if col not in PortfolioSchema.to_schema().columns.keys()]
        for drop in drops:
            result.drop(drop,axis=1,inplace=True)
        result.dropna(inplace=True)
        try:
            result = PortfolioSchema.validate(result)
            return result
        except Exception as e:
            print(str(e))
"""FactorPortfolio: turns factor rows into portfolio weights per rebalance period."""
from pandas import DataFrame
from factorframe.utils.data_processor import DataProcessor as dp
from factorframe.utils.timeframe import TimeFrame
from factorframe.portfolio.weighting import WeightingType
from factorframe.portfolio.base_portfolio import BasePortfolio, PortfolioSchema
from factorframe.portfolio.allocations import AllocationType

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
        """The columns that share one set of weights: the timeframe's period columns
        (DataProcessor.period_columns: e.g. year + quarter, or ISO year + week; the rebalance period,
        not the exact date, so a stock whose first trading day in the period is late is not weighted
        on its own), plus the allocation's own columns."""
        others = [col for col in self._allocation.columns if col != "date"]
        return [*dp.period_columns(self._timeframe), *others]

    def calculate(self, data:DataFrame) -> DataFrame:
        """Factor rows (date, ticker, factor [, group]) to weights per period and allocation group.

        Adds the calendar columns, weights each group, then keeps date, ticker and weight and drops rows
        with empty values. Returns PortfolioSchema rows; raises pandera's SchemaError if they don't fit."""
        result = self.weighting.calculate(
            self._weight_groups(), dp.extract_calendar_horizons(data)
        )
        drops = [col for col in result.columns if col not in PortfolioSchema.to_schema().columns.keys()]
        result = result.drop(columns=drops).dropna()
        return PortfolioSchema.validate(result)

"""BasePortfolio: the contract every portfolio meets; PortfolioSchema: its output (date, ticker, weight)."""
from abc import ABC, abstractmethod
from pandas import DataFrame
import pandera.pandas as pa
from pandera.typing import Series
from factorframe.utils.timeframe import TimeFrame
from factorframe.portfolio.weighting import WeightingType
from factorframe.portfolio.allocation_type import AllocationType

class PortfolioSchema(pa.DataFrameModel):
    """A portfolio's output: date, ticker, weight; no other columns."""
    date: Series[pa.DateTime] = pa.Field()
    ticker: Series[pa.String] = pa.Field()
    weight: Series[pa.Float64] = pa.Field(nullable=False)

    class Config:
        coerce = True
        strict = True

class BasePortfolio(ABC):
    """A portfolio turns factor rows into weights: timeframe (rebalance period), weighting, allocation,
    and calculate(data) returning PortfolioSchema rows."""
        
    @property
    @abstractmethod
    def timeframe(self) -> TimeFrame:
        ...
    
    @property
    @abstractmethod
    def weighting(self) -> WeightingType:
        ...
    
    @property
    @abstractmethod
    def allocation(self) -> AllocationType:
        ...

    @abstractmethod
    def calculate(self,data:DataFrame) -> DataFrame:
        ...
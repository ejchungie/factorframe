"""MeanCompositeFactor: the plain average of the sub-factor columns, row by row."""
import pandas as pd
from pandas import DataFrame
from factorframe.utils.timeframe import TimeFrame
from factorframe.factor.composite.composite_factor import CompositeFactor

class MeanCompositeFactor(CompositeFactor):
    """factor = mean of every column except date, ticker and return."""
    def __init__(self, timeframe: TimeFrame, delay:int, memory:int):
        super().__init__(timeframe)
        self._memory = memory
        self._delay = delay
        self._timeframe = timeframe

    @property
    def timeframe(self) -> TimeFrame:
        return self._timeframe

    @property
    def factor_delay(self) -> int:
        return self._delay

    @property
    def factor_memory(self) -> int:
        return self._memory

    def calculate(self, data: DataFrame) -> DataFrame:
        cols_to_drop = [col for col in ['ticker', 'date',"return"] if col in data.columns]
        data["factor"] = data.drop(columns=cols_to_drop).mean(axis=1)
        return data[["date","ticker","factor"]]

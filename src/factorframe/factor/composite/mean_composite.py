"""MeanCompositeFactor: the plain average of the sub-factor columns, row by row."""
from pandas import DataFrame
from factorframe.utils.timeframe import TimeFrame
from factorframe.factor.composite.composite_factor import CompositeFactor

class MeanCompositeFactor(CompositeFactor):
    """factor = mean of every column except date, ticker and return."""
    def __init__(self, timeframe: TimeFrame, delay:int, memory:int):
        super().__init__(timeframe, delay, memory)

    def calculate(self, data: DataFrame) -> DataFrame:
        missing = {"date", "ticker"} - set(data.columns)
        if missing:
            raise ValueError(f"missing required columns: {sorted(missing)}")
        feature_columns = [
            column for column in data.columns
            if column not in {"date", "ticker", "return"}
        ]
        if not feature_columns:
            raise ValueError("composite data must contain at least one factor column")
        result = data[["date", "ticker", *feature_columns]].copy()
        result["factor"] = result[feature_columns].mean(axis=1)
        return result[["date", "ticker", "factor"]]

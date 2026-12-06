"""SingleFactor: base class for a factor computed from one dataset (financial statements by default)."""
from abc import ABC, abstractmethod
from pandas import DataFrame
import pandera.pandas as pa
from factorframe.factor.base_factor import BaseFactor
from factorframe.data_definitions.financials import FinancialsDataSchema
from factorframe.factor.factor_schema import FactorSchema
class SingleFactor(BaseFactor,ABC):
    """Subclass it: set name, timeframe, factor_delay and factor_memory, and write factor_calculations.

    calculate() validates the input against dependency_schema (FinancialsDataSchema unless
    overridden), sorts by ticker and date, applies factor_shift, then calls factor_calculations."""

        
    @property
    @abstractmethod
    def name(self) -> str:
        ...
        
    @property
    def dependency_schema(self):
        return FinancialsDataSchema

    @property
    def output_schema(self):
        return FactorSchema

    def validate(self, data: DataFrame) -> DataFrame:
        return self.dependency_schema.validate(data)

    def factor_shift(self,data:DataFrame) -> DataFrame:
        """Moves each row's date forward by factor_delay rows of the same ticker (the last rows get NaT)."""
        data["date"] = data.groupby("ticker")["date"].shift(-self.factor_delay)
        return data

    def calculate(self,data: DataFrame) -> DataFrame:
        data = self.dependency_schema.validate(data).copy().sort_values(["ticker", "date"])
        data = self.factor_shift(data)
        data = self.factor_calculations(data)
        return self.output_schema.validate(data).copy().sort_values(["ticker", "date"])
    
    @abstractmethod
    def factor_calculations(self,data:DataFrame) -> DataFrame:
        """Your formula: take the shifted rows, return date, ticker, factor."""
        ...
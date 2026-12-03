from abc import ABC, abstractmethod
from pandas import DataFrame
import pandera.pandas as pa
from factorframe.factor.base_factor import BaseFactor
from factorframe.data_definitions.financials import FinancialsDataSchema
class SingleFactor(BaseFactor,ABC):

        
    @property
    @abstractmethod
    def name(self) -> str:
        ...
        
    @property
    def dependency_schema(self):
        return FinancialsDataSchema

    def validate(self, data: DataFrame) -> DataFrame:
        return self.dependency_schema.validate(data)

    def factor_shift(self,data:DataFrame) -> DataFrame:
        data["date"] = data.groupby("ticker")["date"].shift(-self.factor_delay)
        return data

    def calculate(self,data: DataFrame) -> DataFrame:
        data = self.dependency_schema.validate(data).copy().sort_values(["ticker", "date"])
        data = self.factor_shift(data)
        data = self.factor_calculations(data)
        return data
    
    @abstractmethod
    def factor_calculations(self,data:DataFrame) -> DataFrame:
        ...
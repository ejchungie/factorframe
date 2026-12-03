from abc import ABC, abstractmethod
from pandas import DataFrame
from factorframe.utils.timeframe import TimeFrame

class BaseFactor(ABC):

    @property
    @abstractmethod
    def timeframe(self) -> TimeFrame:
        ...
    
    @property
    @abstractmethod
    def factor_delay(self) -> int:
        ...
    
    @property
    @abstractmethod
    def factor_memory(self) -> int:
        ...
    
    @abstractmethod
    def calculate(self,data: DataFrame) -> DataFrame:
        ...
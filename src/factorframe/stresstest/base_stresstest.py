from abc import ABC, abstractmethod
from factorframe.portfolio.base_portfolio import BasePortfolio
from pandas import DataFrame

class BaseStressTest(ABC):

    @property
    @abstractmethod
    def portfolio(self) -> BasePortfolio:
        ...

    @abstractmethod
    def execute(self,data:DataFrame) -> DataFrame:
        ...
"""BaseStressTest: the contract for running a portfolio through a stress scenario (no implementation yet)."""
from abc import ABC, abstractmethod
from factorframe.portfolio.base_portfolio import BasePortfolio
from pandas import DataFrame

class BaseStressTest(ABC):
    """Holds a portfolio; execute(data) returns the scenario's results."""

    @property
    @abstractmethod
    def portfolio(self) -> BasePortfolio:
        ...

    @abstractmethod
    def execute(self,data:DataFrame) -> DataFrame:
        ...
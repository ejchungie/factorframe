from abc import ABC
from factorframe.factor.base_factor import BaseFactor
from factorframe.utils.timeframe import TimeFrame

class CompositeFactor(BaseFactor,ABC):
    
    def __init__(self,timeframe:TimeFrame):
        self._timeframe = timeframe

    @property
    def timeframe(self) -> TimeFrame:
        return self._timeframe
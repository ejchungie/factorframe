"""AllocationType: which rows share one set of weights in a rebalance period.

INDEXING: all tickers together. PICKING: each value of a `group` column (e.g. a sector)
on its own, so weights sum to 1 within each group."""
from enum import Enum

class AllocationType(Enum):
    """Each member: a short name and the columns weights are grouped by (besides the period)."""
    INDEXING=("index",["date"])
    PICKING=("pick", ["date","group"])
    
    def __init__(self,name_string,columns):
        self.name_string = name_string
        self.columns = columns
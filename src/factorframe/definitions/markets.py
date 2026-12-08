"""MarketTypes: the market regime labels a quarter can carry."""
from enum import Enum

class MarketTypes(Enum):
    """BULL, BEAR or NEUTRAL; each value is its own name."""
    BULL="BULL"
    BEAR="BEAR"
    NEUTRAL="NEUTRAL"
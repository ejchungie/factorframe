"""Weighting functions and WeightingType, the enum that names them.

Each function takes (group columns, data) and returns data plus a `weight` column that sums
to 1 within each group. Add a weighting: write the function, add an enum member."""
from enum import Enum, unique
from typing import Callable
import pandas as pd

def equal_weighting(cols, data) -> pd.DataFrame:
    """Assigns equal weight to all rows within each cross-section. Total sum per group equals 1.0.""" 
    if data.empty:
        return data
    
    df = data.copy()
    # Group by the cross-section columns (e.g., 'date') and count assets to distribute weight evenly
    df["weight"] = df.groupby(cols)["ticker"].transform(lambda x: 1 / len(x))
    return df

## TODO switch to rank weighting in percentiles
def factor_weighting(cols, data) -> pd.DataFrame:
    """Assign long-only factor-proportional weights grouped by cross-section."""
    if data.empty:
            return data

    df = data.copy()

    df["factor_rank"] = (
        df.groupby(cols)["factor"]
        .rank(pct=True)
    )

    df["weight"] = (
        df.groupby(cols)["factor_rank"]
        .transform(lambda x: x / x.sum() if x.sum() != 0 else 0)
    )

    return df.drop(columns=["factor_rank"])

@unique
class WeightingType(Enum):
    """EQUAL: 1/n per ticker. FACTOR: proportional to the factor's percentile rank (long only)."""
    EQUAL = ("equal", equal_weighting)
    FACTOR = ("factor", factor_weighting)

    def __init__(self, key: str, calculate: Callable):
        self.key = key
        self.calculate = calculate

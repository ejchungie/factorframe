"""CorrCompositeFactor: sub-factors weighted by their trailing correlation with `return`, then averaged."""
import pandas as pd
from pandas import DataFrame
from factorframe.utils.timeframe import TimeFrame
from factorframe.factor.composite.composite_factor import CompositeFactor

class CorrCompositeFactor(CompositeFactor):
    """For each date after the first factor_memory dates: each sub-factor is multiplied by its
    correlation with `return` over the previous factor_memory dates, then the columns are averaged.
    A correlation counts as 0 with fewer rows than tickers, zero variance, or |corr| < 0.0005."""
    def __init__(self,timeframe: TimeFrame, delay:int, memory:int):
        super().__init__(timeframe, delay, memory)

    def safe_corr(self,x, y, min_periods):
        """The correlation of x and y over rows where both have values; 0.0 when there are fewer than
        min_periods rows, either side has no variance, or |corr| < 0.0005."""
        df = pd.concat([x, y], axis=1).dropna()

        # Not enough observations
        if len(df) < min_periods:
            return 0.0

        # Zero variance causes divide by zero
        if df.iloc[:, 0].std() == 0 or df.iloc[:, 1].std() == 0:
            return 0.0

        corr = df.iloc[:, 0].corr(df.iloc[:, 1])

        if pd.isna(corr):
            return 0.0

        # Remove weak signals
        if abs(corr) < 0.0005:
            return 0.0
        return corr
        
    def calculate(self, data: DataFrame) -> DataFrame:
        missing = {"date", "ticker", "return"} - set(data.columns)
        if missing:
            raise ValueError(f"missing required columns: {sorted(missing)}")
        unique_dates = list(data["date"].drop_duplicates().sort_values().reset_index(drop=True))
        cols_to_drop = ["ticker", "date", "return"]
        feature_cols = [col for col in data.columns if col not in cols_to_drop]
        if not feature_cols:
            raise ValueError("composite data must contain at least one factor column")
        results = []
        for i in range(self.factor_memory,len(unique_dates)):
            current_date = unique_dates[i]
            min_date = unique_dates[i-self.factor_memory]
            window = data[(data["date"] < current_date) & (data["date"] >= min_date)].copy()
            current_row = data[data["date"] == current_date].copy()
            for col in feature_cols:
                if col in window:
                    corr = self.safe_corr(
                        window[col],
                        window["return"],
                        min_periods=len(data["ticker"].unique())
                    )
                    current_row[col] = corr * current_row[col]
            results.append(current_row)
        if not results:
            return pd.DataFrame(columns=["date", "ticker", "factor"])
        final_data = pd.concat(results, ignore_index=True)
        final_data["factor"] = final_data.drop(columns=cols_to_drop).mean(axis=1)
        return final_data[["date","ticker","factor"]]

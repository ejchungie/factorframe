"""RegressionCompositeFactor: sub-factors combined by a rolling linear regression on `return`."""
import pandas as pd
from pandas import DataFrame
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

from factorframe.utils.timeframe import TimeFrame
from factorframe.factor.composite.composite_factor import CompositeFactor


class RegressionCompositeFactor(CompositeFactor):
    """
    Composite factor that combines multiple sub-factors via a rolling
    multifactor linear regression against `return`.

    For each date, a LinearRegression model is fit on a trailing window
    of `factor_memory` dates using all sub-factor columns as predictors
    and `return` as the target. The fitted model is then used to score
    every row on the current date, producing the "factor" output.

    This is the multivariate analog of CorrCompositeFactor: instead of
    weighting each sub-factor independently by its own correlation with
    return, it jointly estimates coefficients across all sub-factors,
    which naturally accounts for correlation/overlap between them.
    """

    def __init__(
        self,
        timeframe: TimeFrame,
        delay: int,
        memory: int,
        min_periods_buffer: int = 10,
        standardize: bool = True,
        fit_intercept: bool = True,
    ):
        self._timeframe = timeframe
        self._delay = delay
        self._memory = memory
        self._min_periods_buffer = min_periods_buffer
        self._standardize = standardize
        self._fit_intercept = fit_intercept

    @property
    def timeframe(self) -> TimeFrame:
        return self._timeframe

    @property
    def factor_delay(self) -> int:
        # The composite delay is constrained by the maximum sub-factor delay
        return self._delay

    @property
    def factor_memory(self) -> int:
        # The composite memory must cover the longest required sub-factor memory
        return self._memory

    def calculate(self, data: DataFrame) -> DataFrame:
        """Fits on the previous factor_memory dates and scores the next 4 dates, stepping 4 dates at a time.

        Raises if a window or a scoring block is empty. standardize and min_periods_buffer are stored
        but not used yet."""
        unique_dates = list(data["date"].drop_duplicates().sort_values().reset_index(drop=True))
        cols_to_drop = [col for col in ["ticker", "date", "return"] if col in data.columns]
        feature_cols = [c for c in data.columns if c not in cols_to_drop]
        results = []
        for i in range(self.factor_memory,len(unique_dates)-4,4):
            current_date = unique_dates[i]
            max_date = unique_dates[i+4]
            min_date = unique_dates[i-self.factor_memory]
            window = data[(data["date"] < current_date) & (data["date"] >= min_date)]
            current_rows = data[(data["date"] >= current_date) & (data["date"] < max_date)].copy().reset_index(drop=True)
            if window.index.size > 0 and current_rows.index.size > 0:
                model = LinearRegression(fit_intercept=self._fit_intercept)
                model.fit(window[feature_cols], window["return"])
                current_rows["factor"] = model.predict(current_rows[feature_cols])
                results.append(current_rows[["date","ticker","factor"]])
            else:
                raise Exception("not enough rows")

        return pd.concat(results, ignore_index=True)
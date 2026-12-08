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
        super().__init__(timeframe, delay, memory)
        self._min_periods_buffer = min_periods_buffer
        self._standardize = standardize
        self._fit_intercept = fit_intercept

    def calculate(self, data: DataFrame) -> DataFrame:
        """Refit once a year and score through the last date.

        Each block is one year of dates (`timeframe.periods_per_year`, e.g. 4 for quarters). The model is
        fit on the `factor_memory` dates before the block and scores every row in it; the last block
        may be shorter. A block whose window has fewer than `max(min_periods_buffer, features +
        intercept)` rows is skipped."""
        unique_dates = list(data["date"].drop_duplicates().sort_values().reset_index(drop=True))
        cols_to_drop = [col for col in ["ticker", "date", "return"] if col in data.columns]
        feature_cols = [c for c in data.columns if c not in cols_to_drop]
        block = self.timeframe.periods_per_year
        minimum_rows = max(
            self._min_periods_buffer,
            len(feature_cols) + int(self._fit_intercept),
        )
        results = []
        for i in range(self.factor_memory, len(unique_dates), block):
            current_date = unique_dates[i]
            min_date = unique_dates[i-self.factor_memory]
            window = data[(data["date"] < current_date) & (data["date"] >= min_date)]
            in_block = data["date"] >= current_date
            if i + block < len(unique_dates):
                in_block &= data["date"] < unique_dates[i + block]
            current_rows = data[in_block].copy().reset_index(drop=True)
            if len(window) < minimum_rows or current_rows.empty:
                continue
            model = LinearRegression(fit_intercept=self._fit_intercept)
            features = window[feature_cols]
            score_features = current_rows[feature_cols]
            if self._standardize:
                scaler = StandardScaler()
                features = scaler.fit_transform(features)
                score_features = scaler.transform(score_features)
            model.fit(features, window["return"])
            current_rows["factor"] = model.predict(score_features)
            results.append(current_rows[["date","ticker","factor"]])

        if not results:
            return pd.DataFrame(columns=["date", "ticker", "factor"])
        return pd.concat(results, ignore_index=True)

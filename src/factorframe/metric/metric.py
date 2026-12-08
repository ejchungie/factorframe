"""Single-purpose, enum-selected portfolio performance metrics."""
from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional

import numpy as np
import pandas as pd
import pandera.pandas as pa
from pandera.typing import Series


class MetricsInputSchema(pa.DataFrameModel):
    """The common input schema consumed by every metric strategy."""

    date: Series[pa.Date] = pa.Field()
    ticker: Series[str] = pa.Field()
    price: Series[float] = pa.Field(gt=0)
    weight: Series[float] = pa.Field()
    benchmark: Optional[Series[float]] = pa.Field(nullable=True)

    class Config:
        strict = False
        coerce = True


class MetricType(Enum):
    """Select one distinct metric transformation."""

    TOTAL_RETURN = "total_return"
    ANNUALIZED_VOLATILITY = "annualized_volatility"
    SHARPE_RATIO = "sharpe_ratio"
    MAX_DRAWDOWN = "max_drawdown"
    TICKER_TOTAL_RETURN = "ticker_total_return"
    TICKER_ANNUALIZED_VOLATILITY = "ticker_annualized_volatility"
    TICKER_SHARPE_RATIO = "ticker_sharpe_ratio"
    TICKER_MAX_DRAWDOWN = "ticker_max_drawdown"
    TICKER_AVERAGE_RETURN = "ticker_average_return"
    TICKER_AVERAGE_WEIGHT = "ticker_average_weight"

    @property
    def strategy_class(self) -> type["MetricStrategy"]:
        strategies = {
            MetricType.TOTAL_RETURN: TotalReturns,
            MetricType.ANNUALIZED_VOLATILITY: AnnualizedVolatility,
            MetricType.SHARPE_RATIO: SharpeRatio,
            MetricType.MAX_DRAWDOWN: MaxDrawdown,
            MetricType.TICKER_TOTAL_RETURN: TickerTotalReturns,
            MetricType.TICKER_ANNUALIZED_VOLATILITY: TickerAnnualizedVolatility,
            MetricType.TICKER_SHARPE_RATIO: TickerSharpeRatio,
            MetricType.TICKER_MAX_DRAWDOWN: TickerMaxDrawdown,
            MetricType.TICKER_AVERAGE_RETURN: TickerAverageReturn,
            MetricType.TICKER_AVERAGE_WEIGHT: TickerAverageWeight,
        }
        return strategies[self]

    def create(
        self,
        risk_free_rate: float = 0.0,
        periods_per_year: int = 252,
    ) -> "MetricStrategy":
        """Construct the selected metric strategy."""
        return self.strategy_class(
            risk_free_rate=risk_free_rate,
            periods_per_year=periods_per_year,
        )


class MetricStrategy(ABC):
    """Shared preparation and return helpers for one metric strategy."""

    def __init__(self, risk_free_rate: float = 0.0, periods_per_year: int = 252):
        self.risk_free_rate = risk_free_rate
        self.periods_per_year = periods_per_year

    def _prepare(self, data: pd.DataFrame) -> pd.DataFrame:
        """Validate the common schema and sort it by ticker and date."""
        prepared = data.copy()
        prepared["date"] = pd.to_datetime(prepared["date"], utc=True).dt.date
        return MetricsInputSchema.validate(prepared).sort_values(
            ["ticker", "date"]
        ).copy()

    @staticmethod
    def _portfolio_returns(data: pd.DataFrame) -> pd.Series:
        """Convert asset prices and weights into one portfolio return per date.

        Each ticker's return into a date is earned on the weight it held on its previous row, so a
        weight set on a date only earns from the next move (no look-ahead). A ticker's first row
        earns nothing."""
        df = data.copy()
        df["asset_return"] = df.groupby("ticker")["price"].pct_change()
        held_weight = df.groupby("ticker")["weight"].shift(1)
        df["weighted_return"] = df["asset_return"].fillna(0.0) * held_weight.fillna(0.0)
        return df.groupby("date")["weighted_return"].sum().sort_index()

    @staticmethod
    def _benchmark_returns(data: pd.DataFrame) -> pd.Series:
        """Return benchmark returns for each ticker/date row in sorted order."""
        df = data.sort_values(["ticker", "date"]).copy()
        return df.groupby("ticker")["benchmark"].pct_change().fillna(0.0)

    @staticmethod
    def _ticker_returns(data: pd.DataFrame) -> pd.DataFrame:
        """Return sorted rows with one asset return for each ticker/date."""
        df = data.sort_values(["ticker", "date"]).copy()
        df["asset_return"] = df.groupby("ticker")["price"].pct_change()
        return df

    @staticmethod
    def _active_returns(data: pd.DataFrame) -> pd.Series:
        """Exclude the first zero-return anchor from a portfolio return series."""
        returns = MetricStrategy._portfolio_returns(data)
        if returns.empty:
            return returns
        returns.iloc[0] = 0.0
        return returns.iloc[1:]

    @abstractmethod
    def calculate(self, data: pd.DataFrame) -> float:
        """Convert the common input schema into one scalar metric."""
        ...


class TotalReturns(MetricStrategy):
    """Compound portfolio returns into one total return."""

    def calculate(self, data: pd.DataFrame) -> float:
        returns = self._portfolio_returns(self._prepare(data))
        if returns.empty:
            return 0.0
        returns.iloc[0] = 0.0
        return float((1 + returns).cumprod().iloc[-1] - 1.0)


class AnnualizedVolatility(MetricStrategy):
    """Annualize the sample standard deviation of portfolio returns."""

    def calculate(self, data: pd.DataFrame) -> float:
        active_returns = self._active_returns(self._prepare(data))
        if len(active_returns) <= 1:
            return 0.0
        return float(active_returns.std() * np.sqrt(self.periods_per_year))


class SharpeRatio(MetricStrategy):
    """Annualized excess return divided by annualized portfolio volatility."""

    def calculate(self, data: pd.DataFrame) -> float:
        active_returns = self._active_returns(self._prepare(data))
        if len(active_returns) <= 1:
            return 0.0

        daily_volatility = active_returns.std()
        if daily_volatility == 0:
            return 0.0

        daily_risk_free_rate = self.risk_free_rate / self.periods_per_year
        excess_returns = active_returns - daily_risk_free_rate
        return float(
            (excess_returns.mean() / daily_volatility)
            * np.sqrt(self.periods_per_year)
        )


class MaxDrawdown(MetricStrategy):
    """Return the largest peak-to-trough decline in the equity curve."""

    def calculate(self, data: pd.DataFrame) -> float:
        returns = self._portfolio_returns(self._prepare(data))
        if returns.empty:
            return 0.0
        returns.iloc[0] = 0.0

        equity_curve = (1 + returns).cumprod()
        running_maximum = equity_curve.cummax()
        drawdowns = (equity_curve - running_maximum) / running_maximum
        return float(drawdowns.min())


class TickerTotalReturns(MetricStrategy):
    """Compound each ticker's asset returns into one result per ticker."""

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        df = self._ticker_returns(self._prepare(data))
        returns = df["asset_return"].fillna(0.0)
        return returns.groupby(df["ticker"]).apply(
            lambda returns: (1 + returns).prod() - 1.0
        ).rename("total_return")


class TickerAnnualizedVolatility(MetricStrategy):
    """Annualize return volatility independently for each ticker."""

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        df = self._ticker_returns(self._prepare(data))
        return (
            df.groupby("ticker")["asset_return"]
            .std()
            .fillna(0.0)
            .mul(np.sqrt(self.periods_per_year))
            .rename("annualized_volatility")
        )


class TickerSharpeRatio(MetricStrategy):
    """Calculate an annualized excess-return ratio independently per ticker."""

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        df = self._ticker_returns(self._prepare(data))
        daily_risk_free_rate = self.risk_free_rate / self.periods_per_year
        excess_returns = df["asset_return"] - daily_risk_free_rate
        grouped = pd.DataFrame(
            {"excess_return": excess_returns, "ticker": df["ticker"]}
        ).groupby("ticker")["excess_return"]
        daily_volatility = grouped.std()
        result = grouped.mean().div(daily_volatility).mul(
            np.sqrt(self.periods_per_year)
        )
        return result.replace([np.inf, -np.inf], np.nan).fillna(0.0).rename(
            "sharpe_ratio"
        )


class TickerMaxDrawdown(MetricStrategy):
    """Calculate the largest peak-to-trough decline independently per ticker."""

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        df = self._ticker_returns(self._prepare(data))
        df["asset_return"] = df["asset_return"].fillna(0.0)
        df["equity_curve"] = (1 + df["asset_return"]).groupby(
            df["ticker"]
        ).cumprod()
        df["running_maximum"] = df.groupby("ticker")["equity_curve"].cummax()
        df["drawdown"] = (
            df["equity_curve"] - df["running_maximum"]
        ) / df["running_maximum"]
        return df.groupby("ticker")["drawdown"].min().rename("max_drawdown")


class TickerAverageReturn(MetricStrategy):
    """Calculate the arithmetic average return independently per ticker."""

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        df = self._ticker_returns(self._prepare(data))
        return df.groupby("ticker")["asset_return"].mean().rename("average_return")


class TickerAverageWeight(MetricStrategy):
    """Calculate the average portfolio weight independently per ticker."""

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        df = self._prepare(data)
        return df.groupby("ticker")["weight"].mean().rename("average_weight")


class Metrics:
    """Compatibility context for running one selected metric strategy."""

    def __init__(
        self,
        metric_type: MetricType | str = MetricType.TOTAL_RETURN,
        risk_free_rate: float = 0.0,
        periods_per_year: int = 252,
    ) -> None:
        self.metric_type = MetricType(metric_type)
        self.strategy = self.metric_type.create(
            risk_free_rate=risk_free_rate,
            periods_per_year=periods_per_year,
        )

    def calculate(self, data: pd.DataFrame) -> float:
        """Run the one strategy selected at construction time."""
        return self.strategy.calculate(data)

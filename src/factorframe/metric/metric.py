"""Metrics: performance of a backtest's output (date, ticker, price, weight): total return,
annualized volatility, Sharpe ratio, max drawdown; daily equity curve; per-ticker statistics."""
from datetime import date
from typing import TypedDict
import numpy as np
import pandas as pd
import pandera.pandas as pa
from pandera.typing import DataFrame, Series
from factorframe.utils.data_processor import DataProcessor

class MetricsInputSchema(pa.DataFrameModel):
    """Metrics' input: Backtest's output (extra columns allowed)."""
    date: Series[pa.Date] = pa.Field(coerce=True)
    ticker: Series[str] = pa.Field(coerce=True)
    price: Series[float] = pa.Field(gt=0, coerce=True)
    weight: Series[float] = pa.Field(coerce=True)

    class Config:
        strict = False
        coerce = True

class MetricsResult(TypedDict):
    total_return: float
    annualized_volatility: float
    sharpe_ratio: float
    max_drawdown: float

class Metrics(object):
    """Portfolio statistics from daily prices and weights.

    risk_free_rate: yearly rate for the Sharpe ratio. periods_per_year: 252 for daily rows."""
    def __init__(self, risk_free_rate: float = 0.0, periods_per_year: int = 252):
        self.risk_free_rate = risk_free_rate
        self.periods_per_year = periods_per_year

    @pa.check_types
    def calculate(self, data: pd.DataFrame) -> MetricsResult:
        """Daily return = sum of weight x the ticker's price change; equity curve starts at 1.0.

        Returns total_return, annualized_volatility, sharpe_ratio and max_drawdown (negative or 0)."""
        # Step 1: Calculate daily asset returns safely
        df = data.sort_values(["ticker", "date"]).copy()
        df["asset_return"] = df.groupby("ticker")["price"].pct_change()
        
        # Capture the full chronological timeline from your input data
        all_dates = sorted(data["date"].unique())
        if not all_dates:
            return {"total_return": 0.0, "annualized_volatility": 0.0, "sharpe_ratio": 0.0, "max_drawdown": 0.0}

        # Step 2: Compute weighted portfolio returns per day
        df["weighted_return"] = df["asset_return"].fillna(0.0) * df["weight"]
        daily_portfolio_returns = df.groupby("date")["weighted_return"].sum()

        # Step 3: Reconstruct complete equity curve starting at 1.0 baseline
        # We enforce 0.0 return on day 1 to act as the true investment anchor point
        daily_portfolio_returns.loc[all_dates[0]] = 0.0
        daily_portfolio_returns = daily_portfolio_returns.sort_index()

        equity_curve = (1 + daily_portfolio_returns).cumprod()
        total_return = equity_curve.iloc[-1] - 1.0

        # Step 4: Annualized Volatility (exclude the padded day-one 0.0 row for clean variance)
        active_returns = daily_portfolio_returns.iloc[1:]
        daily_vol = active_returns.std() if len(active_returns) > 1 else 0.0
        annualized_vol = daily_vol * np.sqrt(self.periods_per_year)

        # Step 5: Sharpe Ratio
        if daily_vol > 0:
            daily_rf = self.risk_free_rate / self.periods_per_year
            excess_returns = active_returns - daily_rf
            sharpe_ratio = (excess_returns.mean() / daily_vol) * np.sqrt(self.periods_per_year)
        else:
            sharpe_ratio = 0.0

        # Step 6: Maximum Drawdown
        running_max = equity_curve.cummax()
        drawdowns = (equity_curve - running_max) / running_max
        max_drawdown = drawdowns.min()

        return {
            "total_return": float(total_return),
            "annualized_volatility": float(annualized_vol),
            "sharpe_ratio": float(sharpe_ratio),
            "max_drawdown": float(max_drawdown),
        }

    def portfolio(self,data:pd.DataFrame) -> pd.DataFrame:
        """Daily rows: weighted_return and equity_curve (cumulative return, 0 = flat); the first date is dropped."""
        df = data.sort_values(["ticker", "date"]).copy()
        df["asset_return"] = df.groupby("ticker")["price"].pct_change()
        
        # Step 2: Compute weighted portfolio returns per day
        df["weighted_return"] = df["asset_return"].fillna(0.0) * df["weight"]
        daily_df = df.groupby("date").agg({
            "weighted_return":"sum"
        }).reset_index()
        daily_df = daily_df.sort_values("date").iloc[1:]
        # Step 3: Reconstruct complete equity curve starting at 1.0 baseline

        daily_df["equity_curve"] = (daily_df["weighted_return"] + 1).cumprod() - 1
        return daily_df

    def ticker_analysis(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Analyzes and aggregates key historical statistics for each unique ticker,
        returning a DataFrame indexed by ticker.
        """
        # Step 1: Sort and calculate raw asset returns per ticker
        df = data.sort_values(["ticker", "date"]).copy()
        df["asset_return"] = df.groupby("ticker")["price"].pct_change()
        
        analysis_records = []

        # Step 2: Loop through each asset to compute historical metrics
        for ticker in df["ticker"].unique():
            ticker_history = df[df["ticker"] == ticker]
            
            # Extract core arrays
            prices = ticker_history["price"].values
            returns = ticker_history["asset_return"].dropna().values
            weights = ticker_history["weight"].values
            
            if len(prices) == 0:
                continue

            # Calculate individual statistics
            avg_return = float(np.mean(returns)) if len(returns) > 0 else 0.0
            avg_weight = float(np.mean(weights)) if len(weights) > 0 else 0.0
            
            # Annualized Volatility
            daily_vol = float(np.std(returns, ddof=1)) if len(returns) > 1 else 0.0
            volatility = daily_vol * np.sqrt(self.periods_per_year)
            
            # Total Return (based on first and last available prices)
            total_return = (prices[-1] / prices[0]) - 1.0 if prices[0] > 0 else 0.0
            
            # Maximum Drawdown
            running_max = np.maximum.accumulate(prices)
            drawdowns = (prices - running_max) / running_max
            max_drawdown = float(drawdowns.min()) if len(drawdowns) > 0 else 0.0

            # Store stats in a dictionary
            ticker_stats = {
                "ticker": ticker,
                "total_return": total_return,
                "average_return": avg_return,
                "volatility": volatility,
                "max_drawdown": max_drawdown,
                "average_weight": avg_weight
            }
            analysis_records.append(ticker_stats)

        # Convert records into a final clean DataFrame
        result_df = pd.DataFrame(analysis_records)            
        return result_df
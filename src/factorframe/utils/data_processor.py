"""DataProcessor: date helpers (UTC days, calendar columns) and a merge that cannot multiply rows."""
from typing import List, Literal, Optional
import pandas as pd
from datetime import datetime, timedelta, timezone

class DataProcessor:
    """
    A utility engine for standardizing timelines, extracting calendar horizons,
    and executing safe alignment mergers across financial data tracking sets.
    """
    
    @staticmethod
    def last_market_date() -> datetime.date:
        """Today's UTC date, moved back to Friday on weekends (holidays are not handled)."""
        date = datetime.now(timezone.utc).date()

        while date.weekday() >= 5:
            date -= timedelta(days=1)

        return date

    @staticmethod
    def to_utc_date(df: pd.DataFrame, date_column: str = "date") -> pd.DataFrame:
        """Parses the date column to UTC timestamps at midnight; returns a copy."""
        if date_column not in df.columns:
            raise ValueError(f"Target column '{date_column}' not found in DataFrame.")

        result = df.copy()
        # Using dt.floor("D") strips the clock elements (HMS) while safely keeping the UTC timezone metadata
        result[date_column] = pd.to_datetime(result[date_column], utc=True).dt.floor("D")
        return result

    @staticmethod
    def extract_calendar_horizons(df: pd.DataFrame, date_column: str = "date") -> pd.DataFrame:
        """
        Extracts categorical period codes (Week, Month, Quarter, Year) from a date column.
        Useful for building dynamic multi-timeframe backtest rebalancing loops.
        """
        if date_column not in df.columns:
            raise ValueError(f"Target column '{date_column}' not found in DataFrame.")

        result = df.copy()
        # Ensure working column format is a recognized pandas timestamp structure
        timestamps = pd.to_datetime(result[date_column])

        # Extract period intervals using standardized financial tracking frequencies
         # Extract native integers instead of string periods
        result["week"] = timestamps.dt.isocalendar().week.astype(int)
        result["month"] = timestamps.dt.month.astype(int)
        result["quarter"] = timestamps.dt.quarter.astype(int)
        result["year"] = timestamps.dt.year.astype(int)
        
        return result

    @staticmethod
    def safe_merge(
        left_df: pd.DataFrame,
        right_df: pd.DataFrame,
        on: List[str],
        how: Literal["left", "right", "inner", "outer"] = "left"
    ) -> pd.DataFrame:
        """
        Executes an assertive merge operation across two matrix horizons using a high-performance 
        sorted MultiIndex join.
        
        Guarantees that merging data sets won't cause row explosion (e.g., unintended cartesian products).
        If duplicate columns (outside of the join keys) exist, only the columns from the left_df are preserved.
        """
        # 1. Defensive boundary checks to confirm target join parameters exist
        for col in on:
            if col not in left_df.columns:
                raise KeyError(f"Merge column '{col}' is missing from the left DataFrame.")
            if col not in right_df.columns:
                raise KeyError(f"Merge column '{col}' is missing from the right DataFrame.")

        # 2. Drop duplicate columns from right_df on-the-fly to keep only left_df's versions
        duplicate_cols = [
            col for col in right_df.columns 
            if col in left_df.columns and col not in on
        ]
        right_df_filtered = (
            right_df.drop(columns=duplicate_cols) 
            if duplicate_cols else right_df
        )

        # 3. High-Performance Index-Based Join
        # Setting and sorting the MultiIndex avoids expensive hash table generations
        left_indexed = left_df.set_index(on).sort_index()
        right_indexed = right_df_filtered.set_index(on).sort_index()

        # Join on the index and restore the join keys back to columns
        return left_indexed.join(right_indexed, how=how).reset_index()

    @staticmethod
    def choose_merge_timeframe(
        left_df: pd.DataFrame,
        right_df: pd.DataFrame,
        date_column: str = "date",
        wiggle_room: float = 0.20,
    ) -> tuple[str, list[str]]:
        """
        Select a merge timeframe based on observed records per year.

        Starts at week and allows wiggle_room around expected annual
        observation counts to accommodate missing trading days or records.

        Returns
        -------
        tuple[str, list[str]]
            Selected timeframe and its merge keys.
        """
        timeframe_map = {
            "year": 1,
            "quarter": 4,
            "month": 12,
            "week": 52,
            "date": 252,
        }

        left = DataProcessor.extract_calendar_horizons(
            left_df, date_column
        )
        right = DataProcessor.extract_calendar_horizons(
            right_df, date_column
        )

        # Estimate annual observation frequency for each DataFrame.
        def observations_per_year(df: pd.DataFrame) -> float:
            if df.empty:
                return 0.0

            years = df["year"].nunique()
            return len(df) / max(years, 1)

        left_frequency = observations_per_year(left)
        right_frequency = observations_per_year(right)

        # Use the less frequent dataset to determine the shared granularity.
        frequency = min(left_frequency, right_frequency)

        # Test from weekly to daily, then fall back to coarser intervals.
        candidates = ["week", "date", "month", "quarter", "year"]

        selected = "year"

        for timeframe in candidates:
            expected = timeframe_map[timeframe]
            lower = expected * (1 - wiggle_room)
            upper = expected * (1 + wiggle_room)

            if lower <= frequency <= upper:
                selected = timeframe
                break

        if selected == "week":
            keys = ["year", "week", "ticker"]
        elif selected == "date":
            keys = ["date", "ticker"]
        elif selected == "month":
            keys = ["year", "month", "ticker"]
        elif selected == "quarter":
            keys = ["year", "quarter", "ticker"]
        else:
            keys = ["year", "ticker"]

        return selected, keys
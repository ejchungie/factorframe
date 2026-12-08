"""DataProcessor: date helpers (UTC days, calendar columns) and a merge that cannot multiply rows."""
from typing import List, Literal, Optional
import pandas as pd
from datetime import date, datetime, timedelta, timezone

from factorframe.utils.timeframe import TimeFrame

class DataProcessor:
    """
    A utility engine for standardizing timelines, extracting calendar horizons,
    and executing safe alignment mergers across financial data tracking sets.
    """
    
    @staticmethod
    def last_market_date() -> date:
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
        Adds integer calendar columns from a date column: ISO `week` with its ISO year (`iso_year`),
        `month`, `quarter` and calendar `year`. Returns a copy.

        A week near New Year can belong to the other calendar year (31 Dec 2024 is ISO week 1 of
        2025), so weeks are paired with `iso_year`, not `year`.
        """
        if date_column not in df.columns:
            raise ValueError(f"Target column '{date_column}' not found in DataFrame.")

        result = df.copy()
        # Ensure working column format is a recognized pandas timestamp structure
        timestamps = pd.to_datetime(result[date_column])

        # Extract native integers instead of string periods
        iso = timestamps.dt.isocalendar()
        result["iso_year"] = iso.year.astype(int)
        result["week"] = iso.week.astype(int)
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
        Joins right_df onto left_df on `on` with a sorted MultiIndex join.

        Cannot multiply rows: raises ValueError if right_df has the same key more than once.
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
        if not right_indexed.index.is_unique:
            repeated = right_indexed.index[right_indexed.index.duplicated()].unique()
            raise ValueError(
                f"right DataFrame has {len(repeated)} repeated key(s) on {on}, e.g. {repeated[0]}; "
                "the merge would multiply rows"
            )

        # Join on the index and restore the join keys back to columns
        return left_indexed.join(right_indexed, how=how).reset_index()

    @staticmethod
    def period_columns(timeframe: TimeFrame) -> list[str]:
        """The columns that name one period of this timeframe: the date itself, the year, ISO year + week,
        or year + month / quarter. Weeks use the ISO year so a week never straddles two keys."""
        if timeframe in (TimeFrame.DATE, TimeFrame.YEAR):
            return [timeframe.column]
        if timeframe is TimeFrame.WEEK:
            return ["iso_year", "week"]
        return ["year", timeframe.column]

    @staticmethod
    def merge_keys(timeframe: TimeFrame) -> list[str]:
        """The columns two frames join on at this timeframe: its period columns plus the ticker."""
        return [*DataProcessor.period_columns(timeframe), "ticker"]

    @staticmethod
    def choose_merge_timeframe(
        left_df: pd.DataFrame,
        right_df: pd.DataFrame,
        date_column: str = "date",
        wiggle_room: float = 0.20,
    ) -> tuple[TimeFrame, list[str]]:
        """
        Select a merge timeframe based on observed dates per year.

        A timeframe fits when the sparser frame's distinct dates per year fall within
        `wiggle_room` of its `periods_per_year`, to allow for missing days or records.
        Dates are counted once however many tickers share them.
        Checks week first, then date, month, quarter; falls back to year.

        Returns
        -------
        tuple[TimeFrame, list[str]]
            Selected timeframe and its merge keys.
        """
        def observations_per_year(df: pd.DataFrame) -> float:
            if df.empty:
                return 0.0
            years = DataProcessor.extract_calendar_horizons(df, date_column)["year"].nunique()
            return df[date_column].nunique() / max(years, 1)

        # The less frequent dataset sets the shared granularity.
        frequency = min(observations_per_year(left_df), observations_per_year(right_df))

        selected = TimeFrame.YEAR
        for timeframe in (TimeFrame.WEEK, TimeFrame.DATE, TimeFrame.MONTH, TimeFrame.QUARTER):
            expected = timeframe.periods_per_year
            if expected * (1 - wiggle_room) <= frequency <= expected * (1 + wiggle_room):
                selected = timeframe
                break

        return selected, DataProcessor.merge_keys(selected)
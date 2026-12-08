import pandas as pd
import pandera.errors as pa_errors
import pytest
from pandas import DataFrame

from factorframe.definitions.financials import generate_financial_dummy_data
from factorframe.factor.base_factor import BaseFactor
from factorframe.factor.single_factor import SingleFactor
from factorframe.utils.timeframe import TimeFrame


class EquityToAssets(SingleFactor):
    name = "equity_to_assets"
    timeframe = TimeFrame.QUARTER
    factor_delay = 1
    factor_memory = 1

    def factor_calculations(self, data: DataFrame) -> DataFrame:
        data["factor"] = data["total_equity"] / data["total_assets"]
        return data.dropna(subset=["date"])[["date", "ticker", "factor"]]


class KeepsEmptyDates(EquityToAssets):
    def factor_calculations(self, data: DataFrame) -> DataFrame:
        data["factor"] = 1.0
        return data[["date", "ticker", "factor"]]


@pytest.fixture
def financials():
    return generate_financial_dummy_data(num_tickers=3, num_years=1)


def test_base_factor_is_abstract():
    with pytest.raises(TypeError):
        BaseFactor()


def test_output_has_only_factor_schema_columns(financials):
    result = EquityToAssets().calculate(financials)

    assert list(result.columns) == ["date", "ticker", "factor"]
    assert str(result["date"].dt.tz) == "UTC"


def test_delay_moves_each_value_to_the_tickers_next_date(financials):
    result = EquityToAssets().calculate(financials)

    ticker = financials["ticker"].iloc[0]
    rows = financials[financials["ticker"] == ticker].sort_values("date")
    first = rows.iloc[0]
    scored = result[(result["ticker"] == ticker) & (result["date"] == rows.iloc[1]["date"])]

    assert scored["factor"].item() == pytest.approx(first["total_equity"] / first["total_assets"])


def test_delay_drops_each_tickers_last_rows(financials):
    result = EquityToAssets().calculate(financials)

    assert len(result) == len(financials) - 3  # one row per ticker has no later date


def test_output_is_sorted_by_ticker_then_date(financials):
    result = EquityToAssets().calculate(financials)

    assert result.equals(result.sort_values(["ticker", "date"]))


def test_input_is_validated(financials):
    with pytest.raises(pa_errors.SchemaError):
        EquityToAssets().calculate(financials.drop(columns=["total_equity"]))


def test_rows_left_without_a_date_fail_the_output_schema(financials):
    with pytest.raises(pa_errors.SchemaError):
        KeepsEmptyDates().calculate(financials)

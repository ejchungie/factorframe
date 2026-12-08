import pandas as pd
import pandera.errors as pa_errors
import pytest

from factorframe.definitions.financials import FinancialsDataSchema, generate_financial_dummy_data
from factorframe.definitions.markets import MarketTypes
from factorframe.definitions.prices import PriceDataSchema
from factorframe.definitions.stocks import StockSchema


def prices(**overrides):
    row = {"date": pd.Timestamp("2026-01-02", tz="UTC"), "ticker": "AAPL", "price": 100.0, "volume": 10}
    return pd.DataFrame([{**row, **overrides}])


def test_dummy_financials_pass_their_schema():
    data = generate_financial_dummy_data(num_tickers=3, num_years=1)

    validated = FinancialsDataSchema.validate(data)

    assert validated["ticker"].nunique() == 3
    assert validated["date"].min() == pd.Timestamp("1980-01-01", tz="UTC")
    assert (validated["date"].dt.is_quarter_start).all()


def test_dummy_financials_are_sorted_by_date_then_ticker():
    data = generate_financial_dummy_data(num_tickers=3, num_years=1)

    assert data.equals(data.sort_values(["date", "ticker"]).reset_index(drop=True))


def test_financials_optional_columns_may_be_left_out():
    data = generate_financial_dummy_data(num_tickers=2, num_years=1).drop(columns=["revenue", "capex"])

    FinancialsDataSchema.validate(data)


def test_financials_reject_missing_required_column():
    data = generate_financial_dummy_data(num_tickers=2, num_years=1).drop(columns=["net_income"])

    with pytest.raises(pa_errors.SchemaError):
        FinancialsDataSchema.validate(data)


def test_prices_accept_a_valid_row():
    PriceDataSchema.validate(prices())


@pytest.mark.parametrize("overrides", [
    {"price": 0.0},
    {"volume": -1},
    {"ticker": "aapl"},
    {"date": pd.Timestamp("1970-01-01", tz="UTC")},
], ids=["zero_price", "negative_volume", "lowercase_ticker", "before_1980"])
def test_prices_reject_bad_values(overrides):
    with pytest.raises(pa_errors.SchemaError):
        PriceDataSchema.validate(prices(**overrides))


def test_prices_reject_duplicate_date_and_ticker():
    with pytest.raises(pa_errors.SchemaError):
        PriceDataSchema.validate(pd.concat([prices(), prices()], ignore_index=True))


def test_stocks_reject_duplicate_tickers():
    stocks = pd.DataFrame({
        "company_name": ["Apple", "Apple again"],
        "ticker": ["AAPL", "AAPL"],
        "gics_sector": ["Tech", "Tech"],
        "region": ["US", "US"],
    })

    with pytest.raises(pa_errors.SchemaError):
        StockSchema.validate(stocks)


def test_market_types():
    assert [member.value for member in MarketTypes] == ["BULL", "BEAR", "NEUTRAL"]


def test_regimes_accept_a_valid_row():
    from factorframe.definitions.regimes import RegimesDataSchema

    regimes = pd.DataFrame({"year": [2026], "quarter": [1], "market_type": ["BULL"], "volatility": [0.2]})

    RegimesDataSchema.validate(regimes)


def test_macros_accept_a_valid_row():
    from factorframe.definitions.macros import MacrosDataSchema

    macros = pd.DataFrame({"year": [2026], "month": [1], "market": [5000.0], "oil": [70.0],
                           "interest_rate": [0.04], "m2": [21000.0], "gdp": [29000.0]})

    MacrosDataSchema.validate(macros)

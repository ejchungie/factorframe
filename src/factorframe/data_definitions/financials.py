"""FinancialsDataSchema: financial-statement rows, one per date and ticker, that SingleFactor
validates by default; plus generate_financial_dummy_data for tests and examples.

Optional columns (revenue, operating_income, cash, current_assets, current_liabilities, capex,
depreciation_amortization) may be left out; when present they must be floats and may be empty."""
import random
import pandas as pd
import pandera.pandas as pa
import math 
import string
FinancialsDataSchema = pa.DataFrameSchema(
    columns={
        "date": pa.Column(
            pd.DatetimeTZDtype(tz="UTC"),
            pa.Check.ge(pd.Timestamp("1980-01-01", tz="UTC")),
        ),
        "ticker": pa.Column(pa.String, pa.Check.str_matches(r"^[A-Z0-9\.\-]+$")),
        "total_equity": pa.Column(pa.Float, nullable=False),
        "total_assets": pa.Column(pa.Float, nullable=False),
        "total_liabilities": pa.Column(pa.Float, nullable=False),
        # many companies never report gross profit or EPS; the factors that use them skip empty rows
        "gross_profit": pa.Column(pa.Float, nullable=True),
        "net_income": pa.Column(pa.Float, nullable=False),
        "operating_cash_flow": pa.Column(pa.Float, nullable=False),
        "market": pa.Column(pa.Float, nullable=False),
        "earnings_per_share":pa.Column(pa.Float, nullable=True),
        "price":pa.Column(pa.Float, nullable=False),
        "volume":pa.Column(pa.Float, nullable=False),
        # optional statement fields: data without them still passes; when present they are floats and may be
        # empty. Values are stored as reported (capex and depreciation keep the filer's sign).
        "revenue": pa.Column(pa.Float, nullable=True, required=False),
        "operating_income": pa.Column(pa.Float, nullable=True, required=False),
        "cash": pa.Column(pa.Float, nullable=True, required=False),
        "current_assets": pa.Column(pa.Float, nullable=True, required=False),
        "current_liabilities": pa.Column(pa.Float, nullable=True, required=False),
        "capex": pa.Column(pa.Float, nullable=True, required=False),
        "depreciation_amortization": pa.Column(pa.Float, nullable=True, required=False),
    },
    unique_column_names=["date", "ticker"],
    coerce=True,
)


def generate_financial_dummy_data(
    num_tickers: int = 10, num_years: int = 10
) -> pd.DataFrame:
    """Generates sequential dummy data matching constraints, filling every quarter start date sequentially from 1980."""

    # 1. Generate unique random tickers
    tickers = set()
    while len(tickers) < num_tickers:
        length = random.randint(3, 5)
        ticker = "".join(random.choices(string.ascii_uppercase, k=length))
        tickers.add(ticker)
    tickers = list(tickers)

    # 2. Dynamically calculate required quarters to hit exact row count
    start_date = "1980-01-01"
    end_year = 1980 + num_years

    # Create the complete sequential date range
    date_range = pd.date_range(
        start=start_date, end=f"{end_year}-12-31", freq="QS", tz="UTC"
    )

    # 3. Build a complete grid of every ticker for every date
    data = []
    for date in date_range:
        for ticker in tickers:
            eps = round(random.uniform(-2.0, 12.0), 2)
            net_income = round(random.uniform(10.0, 1500.0), 2)
            equity = round(random.uniform(1000, 5000.0), 2)
            assets = round(random.uniform(1000, 5000.0), 2)
            liabilities = round(random.uniform(1000, 5000.0), 2)
            operating_cash_flow = round(random.uniform(100, 500), 2)
            market = round(random.uniform(100, 500), 2)
            price = round(random.uniform(100, 500), 2)
            volume = round(random.uniform(100, 500), 2)
            gross_profit = round(random.uniform(100, 500), 2)

            data.append(
                {
                    "date": date,
                    "ticker": ticker,
                    "earnings_per_share": eps,
                    "total_equity": equity,
                    "total_assets": assets,
                    "total_liabilities": liabilities,
                    "gross_profit": gross_profit,
                    "net_income": net_income,
                    "operating_cash_flow": operating_cash_flow,
                    "market": market,
                    "price": price,
                    "volume": volume,
                    "revenue": round(random.uniform(1000, 5000), 2),
                    "operating_income": round(random.uniform(100, 500), 2),
                    "cash": round(random.uniform(100, 1000), 2),
                    "current_assets": round(random.uniform(500, 2500), 2),
                    "current_liabilities": round(random.uniform(500, 2500), 2),
                    "capex": round(random.uniform(10, 200), 2),
                    "depreciation_amortization": round(random.uniform(10, 200), 2),
                }
            )
    # Return a clean DataFrame sorted chronologically and alphabetically
    df = pd.DataFrame(data)
    return df.sort_values(by=["date", "ticker"]).reset_index(drop=True)

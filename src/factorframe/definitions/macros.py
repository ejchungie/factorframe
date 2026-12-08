"""MacrosDataSchema: monthly macro series, one row per year and month: market level, oil price,
interest rate, M2 money supply and GDP. All values are floats and may not be empty."""
import random
import pandas as pd
import pandera.pandas as pa
import math 
import string

MacrosDataSchema = pa.DataFrameSchema(
    columns={
        "year": pa.Column(pa.Int, nullable=False),
        "month": pa.Column(pa.Int, nullable=False),
        "market": pa.Column(pa.Float, nullable=False),
        "oil": pa.Column(pa.Float, nullable=False),
        "interest_rate": pa.Column(pa.Float, nullable=False),
        "m2": pa.Column(pa.Float, nullable=False),
        "gdp": pa.Column(pa.Float, nullable=False),
    },
    unique=["year","month"],
    coerce=True,
)


# def generate_financial_dummy_data(
#     num_tickers: int = 10, num_years: int = 10
# ) -> pd.DataFrame:
#     """Generates sequential dummy data matching constraints, filling every quarter start date sequentially from 1980."""

#     # 1. Generate unique random tickers
#     tickers = set()
#     while len(tickers) < num_tickers:
#         length = random.randint(3, 5)
#         ticker = "".join(random.choices(string.ascii_uppercase, k=length))
#         tickers.add(ticker)
#     tickers = list(tickers)

#     # 2. Dynamically calculate required quarters to hit exact row count
#     start_date = "1980-01-01"
#     end_year = 1980 + num_years

#     # Create the complete sequential date range
#     date_range = pd.date_range(
#         start=start_date, end=f"{end_year}-12-31", freq="QS", tz="UTC"
#     )

#     # 3. Build a complete grid of every ticker for every date
#     data = []
#     for date in date_range:
#         for ticker in tickers:
#             eps = round(random.uniform(-2.0, 12.0), 2)
#             net_income = round(random.uniform(10.0, 1500.0), 2)
#             equity = round(random.uniform(1000, 5000.0), 2)
#             assets = round(random.uniform(1000, 5000.0), 2)
#             liabilities = round(random.uniform(1000, 5000.0), 2)
#             operating_cash_flow = round(random.uniform(100, 500), 2)
#             market = round(random.uniform(100, 500), 2)
#             price = round(random.uniform(100, 500), 2)
#             volume = round(random.uniform(100, 500), 2)
#             gross_profit = round(random.uniform(100, 500), 2)

#             data.append(
#                 {
#                     "date": date,
#                     "ticker": ticker,
#                     "earnings_per_share": eps,
#                     "total_equity": equity,
#                     "total_assets": assets,
#                     "total_liabilities": liabilities,
#                     "gross_profit": gross_profit,
#                     "net_income": net_income,
#                     "operating_cash_flow": operating_cash_flow,
#                     "market": market,
#                     "price": price,
#                     "volume": volume,
#                     "revenue": round(random.uniform(1000, 5000), 2),
#                     "operating_income": round(random.uniform(100, 500), 2),
#                     "cash": round(random.uniform(100, 1000), 2),
#                     "current_assets": round(random.uniform(500, 2500), 2),
#                     "current_liabilities": round(random.uniform(500, 2500), 2),
#                     "capex": round(random.uniform(10, 200), 2),
#                     "depreciation_amortization": round(random.uniform(10, 200), 2),
#                 }
#             )
#     # Return a clean DataFrame sorted chronologically and alphabetically
#     df = pd.DataFrame(data)
#     return df.sort_values(by=["date", "ticker"]).reset_index(drop=True)

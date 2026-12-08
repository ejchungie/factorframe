"""RegimesDataSchema: the market regime per year and quarter: its MarketTypes label (bull, bear,
neutral) and the quarter's volatility."""
import pandera.pandas as pa

RegimesDataSchema = pa.DataFrameSchema(
    columns={
        "year": pa.Column(pa.Int, nullable=False),
        "quarter": pa.Column(pa.Int, nullable=False),
        "market_type": pa.Column(pa.String, nullable=False),
        "volatility": pa.Column(pa.Float, nullable=False),
    },
    unique=["year","quarter"],
    coerce=True,
)


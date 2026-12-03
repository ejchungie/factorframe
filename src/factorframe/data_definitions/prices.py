"""PriceDataSchema: daily prices, one row per date and ticker (date in UTC, price > 0, volume >= 0)."""
import pandas as pd
import pandera.pandas as pa
from pandera.typing import Series



PriceDataSchema = pa.DataFrameSchema(
    columns={
        "date": pa.Column(
            pd.DatetimeTZDtype(tz="UTC"),
            pa.Check.ge(pd.Timestamp("1980-01-01", tz="UTC")),
        ),
        "ticker": pa.Column(pa.String, pa.Check.str_matches(r"^[A-Z0-9\.\-]+$")),
        "price": pa.Column(pa.Float, pa.Check.gt(0)),
        "volume": pa.Column(pa.Int64, pa.Check.ge(0)),
    },
    unique_column_names=["date", "ticker"],
    coerce=True,
)
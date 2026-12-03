"""FactorSchema: what every factor returns: date (UTC), ticker, factor (float, no NaN); no other
columns. Backtest validates its input against it."""
import pandera.pandas as pa
import pandas as pd
FactorSchema = pa.DataFrameSchema(
    columns={
        "date": (pa.Column(pd.DatetimeTZDtype(tz="UTC"),
                    pa.Check.ge(pd.Timestamp("1980-01-01", tz="UTC")),
                )),
        "ticker": pa.Column(pa.String),
        "factor": pa.Column(pa.Float64, nullable=False),
    },
    coerce=True,
    strict=True,
)
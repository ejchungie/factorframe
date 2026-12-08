"""StockSchema: the stock list (company name, unique ticker, GICS sector, region)."""
import pandera.pandas as pa

StockSchema = pa.DataFrameSchema(
    columns={
        "company_name": pa.Column(
            pa.String, 
            pa.Check.str_length(min_value=1)
        ),
        "ticker": pa.Column(
            pa.String, 
            pa.Check.str_matches(r"^[A-Z0-9\.\-]+$"), 
            nullable=False, 
            unique=True
        ),
        "gics_sector": pa.Column(pa.String),
        "region": pa.Column(pa.String),
    },
    coerce=True,
)

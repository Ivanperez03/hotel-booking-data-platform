"""Give a cancellation risk to each booking with the saved model.

Usage:
    uv run python ml/predict.py
"""

from pathlib import Path

import duckdb
from lightgbm import Booster

DATABASE = Path(__file__).resolve().parents[1] / "data" / "warehouse.duckdb"
MODEL_FILE = DATABASE.with_name("cancellation_model.txt")
LIMIT = 0.4

model = Booster(model_file=MODEL_FILE)
features = model.feature_name()

# The data ends in 2017, so the arrivals the model never saw stand in for new bookings.
with duckdb.connect(str(DATABASE), read_only=True) as connection:
    bookings = connection.sql(
        "select * from analytics.bookings where arrival_date >= '2017-05-01'"
    ).df()

for column in ["distribution_channel", "hotel", "customer_type", "market_segment"]:
    bookings[column] = bookings[column].astype("category")

bookings["risk"] = model.predict(bookings[features])
bookings["warning"] = bookings["risk"] > LIMIT

print(bookings[["booking_id", "hotel", "arrival_date", "risk", "warning"]].head())

with duckdb.connect(str(DATABASE)) as connection:
    connection.sql("create schema if not exists ml")
    connection.sql("""
        create or replace table ml.booking_risk as
        select booking_id, risk, warning
        from bookings
    """)
    print(connection.sql("select warning, count(*) from ml.booking_risk group by warning"))

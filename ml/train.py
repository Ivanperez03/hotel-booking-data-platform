"""Train the model that predicts if a booking will be canceled.

Usage:
    uv run python ml/train.py
"""

from pathlib import Path
from lightgbm import LGBMClassifier
from sklearn.metrics import precision_score, recall_score
from sklearn.metrics import accuracy_score, precision_score, recall_score

import duckdb

DATABASE = Path(__file__).resolve().parents[1] / "data" / "warehouse.duckdb"
MODEL_FILE = DATABASE.with_name("cancellation_model.txt")
TEST_START = "2017-05-01"

# Only what the hotel knows on the day of the booking. Two columns are left out on purpose:
# deposit_type includes payments made after that day, and country is often corrected at check-in.
FEATURES = [
    "lead_time_days",
    "distribution_channel",
    "hotel",
    "nights",
    "adults",
    "children",
    "babies",
    "average_daily_rate",
    "customer_type",
    "market_segment",
]

TARGET = "is_canceled"

# Warn above this risk. An empty room costs more than an extra call, so it is below 0.5.
LIMIT = 0.4

with duckdb.connect(str(DATABASE), read_only=True) as connection:
    bookings = connection.sql("select * from analytics.bookings").df()

for column in ["distribution_channel", "hotel", "customer_type", "market_segment"]:
    bookings[column] = bookings[column].astype("category")

# Learn from the past and check with what came later, as it will happen in the hotel.
train = bookings[bookings["arrival_date"] < TEST_START]
test = bookings[bookings["arrival_date"] >= TEST_START]

model = LGBMClassifier(random_state=42)
model.fit(train[FEATURES], train[TARGET])

print("Accuracy in train:", model.score(train[FEATURES], train[TARGET]))
print("Accuracy in test:", model.score(test[FEATURES], test[TARGET]))

risk = model.predict_proba(test[FEATURES])[:, 1]
warning = risk > LIMIT

print("Accuracy with the limit:", accuracy_score(test[TARGET], warning))
print("Cancellations caught:", recall_score(test[TARGET], warning))
print("Warnings that were right:", precision_score(test[TARGET], warning))

importance = model.booster_.feature_importance("gain")

for value, feature in sorted(zip(importance, FEATURES), reverse=True):
    print(f"{feature}: {100 * value / importance.sum():.0f}%")

model.booster_.save_model(MODEL_FILE)

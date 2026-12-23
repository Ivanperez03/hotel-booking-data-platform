"""Simulate the hotel's booking system, which can be asked what changed on given days.

The dataset only holds the final state of each booking. This module rebuilds two moments:

1. The day the booking was made (arrival date minus lead time): status "Booked".
2. The day its status last changed: "Check-Out", "Canceled" or "No-Show".

Until the second moment the outcome is unknown, so `is_canceled` is empty. Other columns
that may also change over time (such as the assigned room) keep their final value, because
the dataset does not say when they changed.
"""

import csv
from collections.abc import Iterator
from datetime import date, datetime, timedelta
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "hotel_bookings.csv"
MISSING = {"", "NA", "NULL"}

"""
Yield each booking created or updated between start and end, both included.
A booking that changed twice in the period is returned once, in its latest state.
"""
def get_changes(start: date, end: date, csv_path: Path = CSV_PATH) -> Iterator[dict]:
    with csv_path.open(encoding="utf-8", newline="") as file:
        # For each line of the dataset 
        for booking_id, raw in enumerate(csv.DictReader(file), start=1):
            row = {key: None if value in MISSING else value for key, value in raw.items()}
            arrival = datetime.strptime(
                f"{raw['arrival_date_year']} {raw['arrival_date_month']} "
                f"{raw['arrival_date_day_of_month']}",
                "%Y %B %d",
            ).date()
            booked_on = arrival - timedelta(days=int(raw["lead_time"]))
            # Last status change 
            closed_on = date.fromisoformat(raw["reservation_status_date"])

            row["booking_id"] = booking_id
            row["booked_on"] = booked_on
            if start <= closed_on <= end:
                row["updated_on"] = closed_on
            elif start <= booked_on <= end:
                row["updated_on"] = booked_on
                row["is_canceled"] = None
                row["reservation_status"] = "Booked"
                row["reservation_status_date"] = booked_on.isoformat()
            else:
                continue
            yield row

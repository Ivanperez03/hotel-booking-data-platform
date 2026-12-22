"""Load the bookings created or updated between two dates into the warehouse.

Usage:
    uv run python ingestion/load_bookings.py 2016-03-01              # one day
    uv run python ingestion/load_bookings.py 2013-06-24 2017-09-14   # a period
"""

import argparse
from datetime import date
from pathlib import Path

import dlt

from booking_system import get_changes

DATABASE = Path(__file__).resolve().parents[1] / "data" / "warehouse.duckdb"


# TODO 1: turn this function into a dlt resource called "bookings".
# If a booking arrives again, its row must be updated, not duplicated.
def bookings(start: date, end: date):
    # TODO 2: yield the changes that the booking system returns for these dates.
    raise NotImplementedError


def load(start: date, end: date, database: Path = DATABASE) -> None:
    # TODO 3: create a dlt pipeline called "bookings" that writes to the DuckDB file in
    # `database`, inside the dataset "raw". Then run it with the resource and print the result.
    raise NotImplementedError


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat, nargs="?")
    args = parser.parse_args()
    load(args.start, args.end or args.start)


if __name__ == "__main__":
    main()

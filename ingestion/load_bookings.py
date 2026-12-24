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


# updated_on in merge is crucial
@dlt.resource(name='bookings', write_disposition='merge', primary_key=('booking_id', 'updated_on'))
def bookings(start: date, end: date): 
    yield from get_changes(start, end)


def load(start: date, end: date, database: Path = DATABASE) -> None:
    pipeline = dlt.pipeline(
        pipeline_name = 'bookings',
        destination = dlt.destinations.duckdb(str(database)),
        dataset_name = 'raw',
    )
    print(pipeline.run(bookings(start, end)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat, nargs="?")
    args = parser.parse_args()
    load(args.start, args.end or args.start)


if __name__ == "__main__":
    main()

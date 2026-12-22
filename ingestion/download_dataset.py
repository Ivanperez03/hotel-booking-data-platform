"""Download the raw hotel bookings CSV and check that it is the expected file."""

import csv
import urllib.request
from pathlib import Path

URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/"
    "master/data/2020/2020-02-11/hotels.csv"
)
DESTINATION = Path(__file__).resolve().parents[1] / "data" / "raw" / "hotel_bookings.csv"
EXPECTED_ROWS = 119_390
EXPECTED_COLUMNS = 32


def check(path: Path) -> None:
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        columns = len(next(reader))
        rows = sum(1 for _ in reader)
    if (rows, columns) != (EXPECTED_ROWS, EXPECTED_COLUMNS):
        raise ValueError(f"Unexpected dataset shape: {rows} rows, {columns} columns")
    print(f"OK: {rows:,} rows and {columns} columns in {path}")


def main() -> None:
    if not DESTINATION.exists():
        print("Downloading dataset...")
        DESTINATION.parent.mkdir(parents=True, exist_ok=True)
        partial = DESTINATION.with_suffix(".part")
        urllib.request.urlretrieve(URL, partial)
        partial.replace(DESTINATION)
    check(DESTINATION)


if __name__ == "__main__":
    main()

from datetime import date

import duckdb
import pytest

from booking_system import CSV_PATH
from load_bookings import load

pytestmark = pytest.mark.skipif(not CSV_PATH.exists(), reason="Download the dataset first")

DAY = date(2016, 3, 1)


@pytest.fixture
def database(tmp_path, monkeypatch):
    monkeypatch.setenv("DLT_DATA_DIR", str(tmp_path / "dlt"))
    return tmp_path / "test.duckdb"


def query(database, sql):
    with duckdb.connect(str(database), read_only=True) as connection:
        return connection.execute(sql).fetchone()


def test_loads_one_day(database):
    load(DAY, DAY, database)
    assert query(database, "select count(*) from raw.bookings") == (384,)


def test_loading_a_day_twice_does_not_duplicate(database):
    load(DAY, DAY, database)
    load(DAY, DAY, database)
    assert query(database, "select count(*) from raw.bookings") == (384,)


def test_later_changes_update_the_booking(database):
    still_open = """
        select count(*) from raw.bookings
        where booked_on = date '2016-03-01' and reservation_status = 'Booked'
    """
    load(DAY, DAY, database)
    assert query(database, still_open) == (243,)

    load(date(2016, 3, 2), date(2016, 3, 31), database)
    assert query(database, still_open) == (108,)
    assert query(
        database, "select count(*) = count(distinct booking_id) from raw.bookings"
    ) == (True,)

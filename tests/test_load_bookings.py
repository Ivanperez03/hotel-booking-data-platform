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


def test_later_changes_are_kept_as_new_versions(database):
    versions = """
        select count(*), count(distinct booking_id) from raw.bookings
        where booked_on = date '2016-03-01'
    """
    load(DAY, DAY, database)
    before = query(database, versions)
    assert before[0] == before[1]

    load(date(2016, 3, 2), date(2016, 3, 31), database)
    after = query(database, versions)
    assert after[1] == before[1]
    assert after[0] == before[0] + 135
from pathlib import Path

import duckdb
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import data

APP = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"
PAGES = ["overview", "cancellations", "revenue", "occupancy", "risk"]


@pytest.fixture
def warehouse(tmp_path, monkeypatch):
    """Two hotels with 24 months of arrivals: 10 nights a month at 100, then at 150 euros."""
    path = tmp_path / "test.duckdb"
    with duckdb.connect(str(path)) as connection:
        connection.execute("""
            create schema analytics;
            create table analytics.cancellations_by_channel as
                select * from (values ('Direct', 200, 50, 25.0), ('Undefined', 5, 4, 80.0))
                as t(distribution_channel, bookings, canceled_bookings, cancellation_rate);
            create table analytics.monthly_revenue as
                select hotel, month::date as arrival_month, 5 as stays, 10 as nights_sold,
                    if(month < date '2016-09-01', 1000.00, 1500.00) as revenue
                from unnest(['City Hotel', 'Resort Hotel']) as h(hotel),
                    range(date '2015-09-01', date '2017-09-01', interval 1 month) as m(month);
            create table analytics.daily_occupancy as
                select hotel, night::date as night, 10 as occupied_rooms
                from unnest(['City Hotel', 'Resort Hotel']) as h(hotel),
                    range(date '2015-09-01', date '2017-09-05', interval 1 day) as n(night);
            create table analytics.bookings as
                select * from (values
                    (1, 'City Hotel', date '2017-07-01', 2, 'Direct', 100.00, true),
                    (2, 'City Hotel', date '2017-07-02', 1, 'Groups', 80.00, false),
                    (3, 'Resort Hotel', date '2017-07-03', 3, 'Direct', 90.00, true),
                    (4, 'Resort Hotel', date '2017-07-04', 1, 'Direct', 70.00, false))
                as t(booking_id, hotel, arrival_date, nights, market_segment,
                     average_daily_rate, is_canceled);
            create schema ml;
            create table ml.booking_risk as
                select * from (values (1, 1.0, true), (2, 0.5, true), (3, 0.3, false),
                    (4, 0.0, false)) as t(booking_id, risk, warning);
        """)
    monkeypatch.setattr(data, "DATABASE", path)
    st.cache_data.clear()
    yield path
    st.cache_data.clear()


def open_page(name):
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    return app if name == "overview" else app.switch_page(f"views/{name}.py").run()


def figures(page):
    return {metric.label: metric.value for metric in page.metric}


@pytest.mark.parametrize("name", PAGES)
def test_every_page_opens(warehouse, name):
    page = open_page(name)
    assert not page.exception
    assert not page.error
    assert page.metric


def test_overview_compares_the_last_two_years(warehouse):
    page = open_page("overview")
    assert figures(page)["Average price per night"] == "€150"
    assert [metric.delta for metric in page.metric] == ["+50.0%", "+0.0%", "+50.0%"]


def test_filters_change_the_figures(warehouse):
    page = open_page("revenue")
    assert figures(page)["Nights sold"] == "480"
    page.segmented_control(key="hotel").set_value("City Hotel").run()
    assert figures(page)["Nights sold"] == "240"
    page.selectbox(key="period").set_value("2015").run()
    assert figures(page)["Nights sold"] == "40"
    page.selectbox(key="period").set_value("Last 12 months").run()
    assert figures(page)["Nights sold"] == "120"


def test_risk_page_counts_calls_and_hits(warehouse):
    page = open_page("risk")
    assert figures(page)["Bookings to call"] == "2 of 4"
    assert figures(page)["Cancellations caught"] == "50%"
    assert figures(page)["Warnings that were right"] == "50%"
    assert list(page.dataframe[0].value["booking_id"]) == [1, 2]


def test_small_channels_are_named_but_not_charted(warehouse):
    page = open_page("cancellations")
    assert any("fewer than 100 bookings: Unknown" in caption.value for caption in page.caption)


def test_nights_after_the_last_month_of_arrivals_are_left_out(warehouse):
    assert f"{data.daily_occupancy()['night'].max():%Y-%m-%d}" == "2017-08-31"


@pytest.mark.parametrize("name", PAGES)
def test_missing_warehouse_shows_a_message_without_details(warehouse, monkeypatch, name):
    monkeypatch.setattr(data, "DATABASE", warehouse.with_name("missing.duckdb"))
    page = open_page(name)
    assert not page.exception
    assert "not available" in page.error[0].value
    assert "missing.duckdb" not in page.error[0].value


def test_dashboard_cannot_write_or_read_other_files(warehouse, tmp_path):
    secret = tmp_path / "secret.csv"
    secret.write_text("password\n1234\n")
    with pytest.raises(duckdb.Error):
        data.query("drop table analytics.monthly_revenue")
    with pytest.raises(duckdb.Error):
        data.query(f"select * from read_csv('{secret}')")

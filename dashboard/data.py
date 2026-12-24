"""Read the gold tables and the predictions. The dashboard never writes to the warehouse."""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

DATABASE = Path(__file__).resolve().parents[1] / "data" / "warehouse.duckdb"

# With fewer bookings than this, a percentage says very little.
MIN_BOOKINGS = 100
CHANNEL_NAMES = {"TA/TO": "Travel agencies", "Undefined": "Unknown"}


def query(sql: str) -> pd.DataFrame:
    # Without external access, a query cannot read any other file on the computer.
    config = {"enable_external_access": "false"}
    with duckdb.connect(str(DATABASE), read_only=True, config=config) as connection:
        return connection.execute(sql).df()


@st.cache_data(ttl="10m")
def cancellations_by_channel() -> pd.DataFrame:
    channels = query("""
        select
            distribution_channel as channel,
            bookings,
            canceled_bookings,
            bookings - canceled_bookings as kept_bookings,
            cancellation_rate
        from analytics.cancellations_by_channel
        order by cancellation_rate desc
    """)
    channels["channel"] = channels["channel"].replace(CHANNEL_NAMES)
    return channels


@st.cache_data(ttl="10m")
def monthly_revenue() -> pd.DataFrame:
    return query("""
        select
            hotel,
            arrival_month,
            stays,
            nights_sold::int as nights_sold,
            revenue::double as revenue,
            (revenue / nights_sold)::double as price_per_night
        from analytics.monthly_revenue
        order by arrival_month, hotel
    """)


@st.cache_data(ttl="10m")
def daily_occupancy() -> pd.DataFrame:
    # After the last month of arrivals only the end of earlier stays is left, so those nights
    # would look like a fall in occupancy that never happened.
    return query("""
        select hotel, night, occupied_rooms
        from analytics.daily_occupancy
        where night < (
            select max(arrival_month) + interval 1 month from analytics.monthly_revenue
        )
        order by night, hotel
    """)


@st.cache_data(ttl="10m")
def booking_risk() -> pd.DataFrame:
    return query("""
        select
            booking_id,
            hotel,
            arrival_date,
            nights,
            market_segment,
            (nights * average_daily_rate)::double as booking_value,
            risk,
            warning,
            is_canceled
        from ml.booking_risk
        join analytics.bookings using (booking_id)
        order by risk desc, booking_id
    """)

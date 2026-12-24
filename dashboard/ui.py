"""Pieces shared by every page: style, cards and filters."""

from pathlib import Path

import pandas as pd
import streamlit as st

LOGO = str(Path(__file__).parent / "assets" / "logo.svg")
HOTELS = ["City Hotel", "Resort Hotel"]
ALL_DATES = "All dates"
LAST_YEAR = "Last 12 months"


def theme() -> str:
    return "dark" if st.context.theme.type == "dark" else "light"


def apply_style() -> None:
    """Tint the page, so that the cards stand out."""
    page, card_color = {"light": ("#f5f7fa", "#ffffff"), "dark": ("#11151b", "#1a2028")}[theme()]
    st.html(f"""<style>
        .stApp, .stAppHeader {{ background: {page}; }}
        [class*="st-key-card-"] {{ background: {card_color}; }}
    </style>""")


def card(name: str):
    """Return a bordered box. Each name can be used once per page."""
    return st.container(border=True, key=f"card-{name}")


def key_figures(figures: list[dict]) -> None:
    for number, (column, figure) in enumerate(zip(st.columns(len(figures)), figures)):
        with column, card(f"figure-{number}"):
            st.metric(**figure)


def keep_filters() -> None:
    """Remember the chosen filters when the visitor changes page."""
    for key in ("hotel", "period"):
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]


def hotel_filter() -> list[str]:
    st.session_state.setdefault("hotel", "Both hotels")
    choice = st.segmented_control("Hotel", ["Both hotels", *HOTELS], key="hotel", required=True)
    return HOTELS if choice == "Both hotels" else [choice]


def filters(dates: pd.Series) -> tuple[list[str], pd.Timestamp, pd.Timestamp]:
    """Show the hotel and period filters and return the hotels, first day and last day."""
    first, last = dates.min(), dates.max()
    years = [str(year) for year in range(first.year, last.year + 1)]
    st.session_state.setdefault("period", ALL_DATES)

    with st.container(horizontal=True, vertical_alignment="top"):
        hotels = hotel_filter()
        period = st.selectbox("Period", [ALL_DATES, LAST_YEAR, *years], key="period", width=200)

    if period == LAST_YEAR:
        first = last.to_period("M").to_timestamp() - pd.DateOffset(months=11)
    elif period != ALL_DATES:
        first, last = pd.Timestamp(f"{period}-01-01"), pd.Timestamp(f"{period}-12-31")
    return hotels, first, last


def millions(amount: float) -> str:
    return f"€{amount / 1e6:.2f}M"

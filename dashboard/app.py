"""Hotel bookings dashboard.

Usage:
    uv run streamlit run dashboard/app.py
"""

import logging

import duckdb
import streamlit as st

import ui

st.set_page_config(page_title="Hotel performance", page_icon=ui.LOGO, layout="wide")
st.logo(ui.LOGO, size="large")
ui.apply_style()
ui.keep_filters()

page = st.navigation(
    [
        st.Page("views/overview.py", title="Overview", icon=":material/dashboard:", default=True),
        st.Page("views/cancellations.py", title="Cancellations", icon=":material/event_busy:"),
        st.Page("views/revenue.py", title="Revenue", icon=":material/payments:"),
        st.Page("views/occupancy.py", title="Occupancy", icon=":material/hotel:"),
        st.Page("views/risk.py", title="Cancellation risk", icon=":material/notifications_active:"),
    ],
    position="top",
)

try:
    page.run()
except duckdb.Error:
    logging.exception("The warehouse could not be read")
    st.error("The data is not available right now. Please try again in a few minutes.")

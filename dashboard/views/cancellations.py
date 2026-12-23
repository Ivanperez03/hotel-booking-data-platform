import streamlit as st

import charts
import data
import ui

channels = data.cancellations_by_channel()
common = channels[channels["bookings"] >= data.MIN_BOOKINGS]
rare = channels[channels["bookings"] < data.MIN_BOOKINGS]

st.title("Cancellations")
st.caption("Share of bookings that do not end in a stay, by booking channel. All dates.")

bookings, canceled = channels["bookings"].sum(), channels["canceled_bookings"].sum()
ui.key_figures(
    [
        {"label": "Cancellation rate", "value": f"{100 * canceled / bookings:.1f}%"},
        {"label": "Canceled bookings", "value": f"{canceled:,}"},
        {"label": "All bookings", "value": f"{bookings:,}"},
    ]
)

with ui.card("chart"):
    rate, volume, table = st.tabs(["Cancellation rate", "Number of bookings", "Table"])
    rate.altair_chart(charts.cancellation_rate(common, ui.theme()))
    volume.altair_chart(charts.booking_volume(common, ui.theme()))
    table.dataframe(
        channels,
        hide_index=True,
        column_config={
            "channel": "Channel",
            "bookings": st.column_config.NumberColumn("All bookings", format="localized"),
            "canceled_bookings": st.column_config.NumberColumn("Canceled", format="localized"),
            "kept_bookings": st.column_config.NumberColumn("Not canceled", format="localized"),
            "cancellation_rate": st.column_config.NumberColumn("Canceled (%)", format="%.1f"),
        },
    )

notes = "Travel agencies include tour operators. No-shows count as canceled."
if not rare.empty:
    names = ", ".join(rare["channel"])
    notes += f" Not in the charts, with fewer than {data.MIN_BOOKINGS} bookings: {names}."
st.caption(notes)

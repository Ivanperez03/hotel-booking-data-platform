import streamlit as st

import charts
import data
import ui

bookings = data.booking_risk()

st.title("Cancellation risk")
first, last = bookings["arrival_date"].min(), bookings["arrival_date"].max()
st.caption(
    f"Bookings arriving from {first:%B} to {last:%B %Y}. The model learned from earlier "
    "arrivals and never saw these, so they stand in for new bookings."
)

shown = bookings[bookings["hotel"].isin(ui.hotel_filter())]
flagged = shown[shown["warning"]]
canceled = shown[shown["is_canceled"]]

ui.key_figures(
    [
        {"label": "Bookings to call", "value": f"{len(flagged):,} of {len(shown):,}"},
        {"label": "Value of those bookings", "value": ui.millions(flagged["booking_value"].sum())},
        {
            "label": "Cancellations caught",
            "value": f"{100 * canceled['warning'].mean():.0f}%",
            "help": "Of all the bookings that were canceled, how many the model warned about.",
        },
        {
            "label": "Warnings that were right",
            "value": f"{100 * flagged['is_canceled'].mean():.0f}%",
            "help": "Of all the bookings the model warned about, how many were canceled.",
        },
    ]
)

with ui.card("chart"):
    calls, check = st.tabs(["Who to call first", "Can the model be trusted?"])
    calls.dataframe(
        flagged.drop(columns=["warning", "is_canceled"]),
        hide_index=True,
        height=420,
        column_config={
            "booking_id": st.column_config.NumberColumn("Booking", format="%d"),
            "hotel": "Hotel",
            "arrival_date": st.column_config.DateColumn("Arrival", format="DD MMM YYYY"),
            "nights": "Nights",
            "market_segment": "Type of sale",
            "booking_value": st.column_config.NumberColumn("Value", format="euro"),
            "risk": st.column_config.ProgressColumn(
                "Risk", format="percent", min_value=0, max_value=1
            ),
        },
    )
    with check:
        st.altair_chart(charts.risk_check(shown, ui.theme()))
        st.caption(
            "Each bar groups bookings with a similar risk and shows how many were canceled. "
            "The model is reliable when the bars match the risk below them."
        )
st.caption(
    "The highest risks are mostly group bookings, where an agency cancels many rooms at once, "
    "so one call can cover several rows."
)

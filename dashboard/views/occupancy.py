import streamlit as st

import charts
import data
import ui

occupancy = data.daily_occupancy()

st.title("Occupancy")
st.caption("Rooms in use each night. The day of departure does not count.")

hotels, first, last = ui.filters(occupancy["night"])
shown = occupancy[occupancy["hotel"].isin(hotels) & occupancy["night"].between(first, last)]

rooms = shown.groupby("night")["occupied_rooms"].sum()
ui.key_figures(
    [
        {"label": "Average rooms per night", "value": f"{rooms.mean():.0f}"},
        {"label": "Most rooms in one night", "value": f"{rooms.max():,}"},
        {"label": "Busiest night", "value": f"{rooms.idxmax():%d %b %Y}"},
    ]
)

with ui.card("chart"):
    nightly, weekly, table = st.tabs(["Every night", "By day of the week", "Table"])
    with nightly:
        for hotel in hotels:
            st.subheader(hotel)
            nights = shown[shown["hotel"] == hotel]
            highest = int(shown["occupied_rooms"].max())
            st.altair_chart(charts.by_night(nights, highest, ui.theme()))
    weekly.altair_chart(charts.by_weekday(shown, ui.theme()))
    table.dataframe(
        shown,
        hide_index=True,
        column_config={
            "hotel": "Hotel",
            "night": st.column_config.DateColumn("Night", format="DD MMM YYYY"),
            "occupied_rooms": "Occupied rooms",
        },
    )
st.caption(
    "The source does not say how many rooms each hotel has, so there is no occupancy rate. "
    "The first nights of July 2015 look low because earlier arrivals are not in the data."
)

import streamlit as st

import charts
import data
import ui

revenue = data.monthly_revenue()

st.title("Revenue")
st.caption("Income from stays, counted in the month of arrival. Canceled bookings are left out.")

hotels, first, last = ui.filters(revenue["arrival_month"])
shown = revenue[revenue["hotel"].isin(hotels) & revenue["arrival_month"].between(first, last)]

total, nights = shown["revenue"].sum(), shown["nights_sold"].sum()
ui.key_figures(
    [
        {"label": "Revenue", "value": ui.millions(total)},
        {"label": "Stays", "value": f"{shown['stays'].sum():,}"},
        {"label": "Nights sold", "value": f"{nights:,}"},
        {"label": "Average price per night", "value": f"€{total / nights:.0f}"},
    ]
)

with ui.card("chart"):
    income, price, sold, table = st.tabs(["Revenue", "Price per night", "Nights sold", "Table"])
    income.altair_chart(charts.by_month(shown, "revenue", "Revenue (€)", ui.theme()))
    price.altair_chart(
        charts.by_month(shown, "price_per_night", "Price per night (€)", ui.theme())
    )
    sold.altair_chart(charts.by_month(shown, "nights_sold", "Nights sold", ui.theme()))
    table.dataframe(
        shown,
        hide_index=True,
        column_config={
            "hotel": "Hotel",
            "arrival_month": st.column_config.DateColumn("Month of arrival", format="MMM YYYY"),
            "stays": st.column_config.NumberColumn("Stays", format="localized"),
            "nights_sold": st.column_config.NumberColumn("Nights sold", format="localized"),
            "revenue": st.column_config.NumberColumn("Revenue", format="euro"),
            "price_per_night": st.column_config.NumberColumn("Price per night", format="euro"),
        },
    )
st.caption("Prices are assumed to be in euros, because the source does not say.")

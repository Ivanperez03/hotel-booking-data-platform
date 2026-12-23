import pandas as pd
import streamlit as st

import charts
import data
import ui

channels = data.cancellations_by_channel()
revenue = data.monthly_revenue()

months = revenue.groupby("arrival_month")[["revenue", "nights_sold"]].sum()
months["price"] = months["revenue"] / months["nights_sold"]
year, previous = months.iloc[-12:], months.iloc[-24:-12]


def year_figure(label: str, value: float, before: float, column: str, text: str) -> dict:
    figure = {"label": label, "value": text, "chart_data": year[column], "chart_type": "area"}
    if len(previous) == 12:
        figure |= {
            "delta": f"{100 * (value / before - 1):+.1f}%",
            "delta_description": "vs. previous 12 months",
        }
    return figure


st.title("Hotel performance")
last_month = revenue["arrival_month"].max()
st.caption(f"Two hotels in Portugal. Data up to {last_month:%B %Y}.")

st.subheader("Last 12 months")
total, nights = year["revenue"].sum(), year["nights_sold"].sum()
total_before, nights_before = previous["revenue"].sum(), previous["nights_sold"].sum()
price = total / nights
price_before = total_before / nights_before if nights_before else 0
ui.key_figures(
    [
        year_figure("Revenue", total, total_before, "revenue", ui.millions(total)),
        year_figure("Nights sold", nights, nights_before, "nights_sold", f"{nights:,.0f}"),
        year_figure("Average price per night", price, price_before, "price", f"€{price:.0f}"),
    ]
)

left, right = st.columns([3, 2])
with left, ui.card("revenue"):
    st.subheader("Revenue by month of arrival")
    st.altair_chart(charts.by_month(revenue, "revenue", "Revenue (€)", ui.theme(), 300))
with right, ui.card("cancellations"):
    st.subheader("Cancellation rate by channel")
    common = channels[channels["bookings"] >= data.MIN_BOOKINGS]
    st.altair_chart(charts.cancellation_rate(common, ui.theme()).properties(height=300))

with ui.card("findings"):
    st.subheader("Key findings")
    top, bottom = common.iloc[0], common.iloc[-1]
    share = 100 * top["bookings"] / channels["bookings"].sum()
    best, worst = year["revenue"].idxmax(), year["revenue"].idxmin()
    drop = 100 * (1 - year["revenue"].min() / year["revenue"].max())
    st.markdown(
        f"- **{top['channel']} have the highest cancellation rate, {top['cancellation_rate']:.1f}%.** "
        f"They bring {share:.0f}% of all bookings. The lowest rate is "
        f"{bottom['cancellation_rate']:.1f}% ({bottom['channel']}).\n"
        f"- **Revenue is very seasonal.** In the last 12 months it was {drop:.0f}% lower in "
        f"{worst:%B} than in {best:%B}."
    )

with st.expander("About this data"):
    st.markdown(
        "- Revenue is counted in the month of arrival, and canceled bookings are left out.\n"
        "- The cancellation rate covers all dates, and no-shows count as canceled.\n"
        "- Prices are assumed to be in euros, because the source does not say.\n"
        "- Source: Antonio, Almeida and Nunes (2019), *Hotel booking demand datasets*."
    )

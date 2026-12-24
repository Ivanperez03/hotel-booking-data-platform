"""Build the charts. Each function takes a table and returns a chart."""

import altair as alt
import pandas as pd

from ui import HOTELS

COLORS = {"light": ["#257de0", "#f47230"], "dark": ["#338ced", "#e76624"]}
NEUTRAL = {"light": "#cbd2db", "dark": "#4b5563"}
LABEL = {"light": "#5b6675", "dark": "#a9b3c0"}


def hotel_color(hotels: list[str], theme: str) -> alt.Color:
    # The scale always holds both hotels, so each one keeps its color when it is alone.
    legend = alt.Legend(orient="top", values=hotels) if len(hotels) > 1 else None
    scale = alt.Scale(domain=HOTELS, range=COLORS[theme])
    return alt.Color("hotel:N", title=None, scale=scale, legend=legend)


def cancellation_rate(channels: pd.DataFrame, theme: str) -> alt.LayerChart:
    base = alt.Chart(channels).encode(
        x=alt.X(
            "cancellation_rate:Q",
            title="Canceled bookings (%)",
            scale=alt.Scale(domain=[0, 1.15 * channels["cancellation_rate"].max()]),
            axis=alt.Axis(tickCount=5),
        ),
        y=alt.Y("channel:N", title=None, sort="-x", axis=alt.Axis(labelLimit=200)),
        tooltip=[
            alt.Tooltip("channel:N", title="Channel"),
            alt.Tooltip("cancellation_rate:Q", title="Canceled (%)", format=".1f"),
            alt.Tooltip("canceled_bookings:Q", title="Canceled bookings", format=","),
            alt.Tooltip("bookings:Q", title="All bookings", format=","),
        ],
    )
    bars = base.mark_bar(size=22, cornerRadiusEnd=4, color=COLORS[theme][0])
    labels = base.mark_text(align="left", dx=6, fontSize=13, color=LABEL[theme]).encode(
        text=alt.Text("cancellation_rate:Q", format=".1f")
    )
    return (bars + labels).properties(height=240)


def booking_volume(channels: pd.DataFrame, theme: str) -> alt.Chart:
    outcomes = channels.rename(
        columns={"canceled_bookings": "Canceled", "kept_bookings": "Not canceled"}
    ).melt(["channel", "bookings"], ["Canceled", "Not canceled"], "outcome", "total")
    return (
        alt.Chart(outcomes)
        .mark_bar(size=22)
        .encode(
            x=alt.X("total:Q", title="Bookings", axis=alt.Axis(tickCount=5, format=",d")),
            y=alt.Y("channel:N", title=None, sort="-x", axis=alt.Axis(labelLimit=200)),
            color=alt.Color(
                "outcome:N",
                title=None,
                scale=alt.Scale(
                    domain=["Canceled", "Not canceled"],
                    range=[COLORS[theme][0], NEUTRAL[theme]],
                ),
                legend=alt.Legend(orient="top"),
            ),
            order=alt.Order("outcome:N"),
            tooltip=[
                alt.Tooltip("channel:N", title="Channel"),
                alt.Tooltip("outcome:N", title="Outcome"),
                alt.Tooltip("total:Q", title="Bookings", format=","),
                alt.Tooltip("bookings:Q", title="All bookings", format=","),
            ],
        )
        .properties(height=280)
    )


def by_month(
    months: pd.DataFrame, column: str, title: str, theme: str, height: int = 340
) -> alt.LayerChart:
    hotels = sorted(months["hotel"].unique())
    nearest = alt.selection_point(
        on="pointerover", nearest=True, fields=["arrival_month"], empty=False
    )
    base = alt.Chart(months).encode(
        x=alt.X(
            "arrival_month:T", title=None, axis=alt.Axis(format="%b %Y", tickCount=8, grid=False)
        ),
        y=alt.Y(f"{column}:Q", title=title, axis=alt.Axis(tickCount=5, format="~s")),
        color=hotel_color(hotels, theme),
        tooltip=[
            alt.Tooltip("hotel:N", title="Hotel"),
            alt.Tooltip("arrival_month:T", title="Month", format="%B %Y"),
            alt.Tooltip("revenue:Q", title="Revenue (€)", format=",.0f"),
            alt.Tooltip("nights_sold:Q", title="Nights sold", format=","),
            alt.Tooltip("price_per_night:Q", title="Price per night (€)", format=".0f"),
        ],
    )
    points = (
        base.mark_point(size=80, filled=True)
        .encode(opacity=alt.when(nearest).then(alt.value(1)).otherwise(alt.value(0)))
        .add_params(nearest)
    )
    return (base.mark_line(strokeWidth=2.5) + points).properties(height=height)


def by_night(nights: pd.DataFrame, highest: int, theme: str) -> alt.LayerChart:
    hotel = nights["hotel"].iloc[0]
    color = COLORS[theme][HOTELS.index(hotel)]
    nearest = alt.selection_point(on="pointerover", nearest=True, fields=["night"], empty=False)
    base = alt.Chart(nights).encode(
        x=alt.X("night:T", title=None, axis=alt.Axis(format="%b %Y", tickCount=8, grid=False)),
        # Both hotels share the same scale, so their charts can be compared.
        y=alt.Y(
            "occupied_rooms:Q",
            title="Occupied rooms",
            scale=alt.Scale(domain=[0, highest]),
            axis=alt.Axis(tickCount=5),
        ),
        tooltip=[
            alt.Tooltip("night:T", title="Night", format="%A, %d %B %Y"),
            alt.Tooltip("occupied_rooms:Q", title="Occupied rooms"),
        ],
    )
    points = (
        base.mark_point(size=80, filled=True, color=color)
        .encode(opacity=alt.when(nearest).then(alt.value(1)).otherwise(alt.value(0)))
        .add_params(nearest)
    )
    return (base.mark_line(strokeWidth=1.5, color=color) + points).properties(height=210)


def by_weekday(nights: pd.DataFrame, theme: str) -> alt.Chart:
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    average = (
        nights.assign(weekday=nights["night"].dt.day_name())
        .groupby(["hotel", "weekday"], as_index=False)["occupied_rooms"]
        .mean()
    )
    hotels = sorted(average["hotel"].unique())
    return (
        alt.Chart(average)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X("weekday:N", title=None, sort=days, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("hotel:N", scale=alt.Scale(paddingInner=0.08)),
            y=alt.Y("occupied_rooms:Q", title="Average occupied rooms", axis=alt.Axis(tickCount=5)),
            color=hotel_color(hotels, theme),
            tooltip=[
                alt.Tooltip("hotel:N", title="Hotel"),
                alt.Tooltip("weekday:N", title="Night"),
                alt.Tooltip("occupied_rooms:Q", title="Average occupied rooms", format=".0f"),
            ],
        )
        .properties(height=340)
    )


def risk_check(bookings: pd.DataFrame, theme: str) -> alt.LayerChart:
    """Compare the predicted risk, in bands of 10 points, with what happened."""
    band = (bookings["risk"] * 10).astype(int).clip(upper=9)
    checked = (
        bookings.assign(band=band)
        .groupby("band", as_index=False)
        .agg(
            bookings=("risk", "size"), predicted=("risk", "mean"), canceled=("is_canceled", "mean")
        )
    )
    checked["label"] = checked["band"].map(lambda low: f"{low * 10}–{low * 10 + 10}%")
    base = alt.Chart(checked).encode(
        x=alt.X(
            "label:N",
            title="Risk given by the model",
            sort=alt.SortField("band"),
            axis=alt.Axis(labelAngle=0),
        ),
        y=alt.Y(
            "canceled:Q",
            title="Bookings that were canceled",
            scale=alt.Scale(domain=[0, 1.05], nice=False),
            axis=alt.Axis(format="%", values=[0, 0.25, 0.5, 0.75, 1]),
        ),
        tooltip=[
            alt.Tooltip("label:N", title="Risk band"),
            alt.Tooltip("predicted:Q", title="Average risk", format=".0%"),
            alt.Tooltip("canceled:Q", title="Canceled", format=".0%"),
            alt.Tooltip("bookings:Q", title="Bookings", format=","),
        ],
    )
    bars = base.mark_bar(cornerRadiusEnd=4, color=COLORS[theme][0])
    labels = base.mark_text(dy=-8, fontSize=13, color=LABEL[theme]).encode(
        text=alt.Text("canceled:Q", format=".0%")
    )
    return (bars + labels).properties(height=340)

# Hotel Booking Data Platform

An end-to-end data platform that takes hotel bookings from raw files to a cancellation prediction.

> **Status:** in progress. Ingestion, data models, quality tests and the dashboard are done; the cancellation model is next.

## Architecture

```mermaid
flowchart LR
    A[Bookings CSV] --> B[Daily ingestion<br/>dlt]
    B --> C[(Warehouse<br/>DuckDB)]
    C --> D[Models and quality tests<br/>dbt]
    D --> E[Dashboard<br/>Streamlit]
    D --> F[Cancellation model<br/>LightGBM]
    G[Airflow] -. runs daily .-> B
```

## Roadmap

- [x] Project setup and dataset download
- [x] Daily ingestion
- [x] Models and data quality tests
- [x] Dashboard
- [ ] Cancellation model
- [ ] Daily orchestration

## Getting started

Requires [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python ingestion/download_dataset.py
```

Load the bookings. Two periods are enough to see bookings change over time:

```bash
uv run python ingestion/load_bookings.py 2013-06-24 2016-12-31
uv run python ingestion/load_bookings.py 2017-01-01 2017-09-14
```

Build the tables and run the data quality tests:

```bash
cd transform
uv run dbt build
```

Go back to the project root and open the dashboard at http://localhost:8501:

```bash
cd ..
uv run streamlit run dashboard/app.py
```

Run the code tests from the project root with `uv run pytest`.

## Data layers

| Layer | Tables | Content |
|---|---|---|
| Bronze | `raw.bookings` | Every version of every booking, as it arrived |
| Silver | `stg_bookings`, `bookings`, `quarantined_bookings` | Latest version of each booking, typed and checked |
| Gold | `cancellations_by_channel`, `monthly_revenue`, `daily_occupancy` | Answers to business questions |

## Data quality

No booking is dropped silently. Bookings that break a rule go to `quarantined_bookings` with the reason, and a test checks that valid plus quarantined bookings equal the bookings received.

| Bookings | Count |
|---|---|
| Received | 119,390 |
| Valid | 118,563 |
| Quarantined | 827 |

The rules and the meaning of each metric are in the [business glossary](docs/glossary.md). Every column is described next to its model, in [silver](transform/models/silver/schema.yml) and [gold](transform/models/gold/schema.yml).

## Dashboard

![Overview page with key figures, monthly revenue and cancellations by channel](docs/dashboard.png)

| File | What it does |
|---|---|
| `dashboard/app.py` | Entry point and navigation |
| `dashboard/views/` | One file per page: overview, cancellations, revenue and occupancy |
| `dashboard/data.py` | Queries to the gold tables |
| `dashboard/charts.py` | Charts |
| `dashboard/ui.py` | Style, cards and filters shared by the pages |
| `.streamlit/config.toml` | Theme, server and security settings |

The dashboard opens the warehouse in read-only mode, only queries aggregated tables, and is only reachable from the computer that runs it. It has no login, so add one before publishing it.

## How daily data is simulated

The dataset only holds the final state of each booking. `ingestion/booking_system.py` rebuilds when each booking was made and when its status last changed, so the pipeline can ask what is new on a given day. The outcome stays empty until the day it was known.

Other details that may have changed over time, such as the assigned room, always show their final value.

## Known limitations

- The dataset does not say how many rooms each hotel has, so occupancy is a number of rooms, not a percentage.
- The source has no booking identifier. 31,994 rows are exact copies of another row, and there is no way to tell whether they are errors or separate bookings, so all of them are kept.

## Data

119,390 bookings from two hotels in Portugal, with arrivals from July 2015 to August 2017.

Source: Antonio, N., de Almeida, A. and Nunes, L. (2019), [Hotel booking demand datasets](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6297060/), *Data in Brief*, 22. Downloaded from the [TidyTuesday copy](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11).

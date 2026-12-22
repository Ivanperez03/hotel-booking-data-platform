# Hotel Booking Data Platform

An end-to-end data platform that takes hotel bookings from raw files to a cancellation prediction.

> **Status:** in progress. The project setup and the booking system simulator are done; daily ingestion is next.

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
- [ ] Daily ingestion
- [ ] Models and data quality tests
- [ ] Dashboard
- [ ] Cancellation model
- [ ] Daily orchestration

## Getting started

Requires [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python ingestion/download_dataset.py
```

Run the tests with `uv run pytest`.

## How daily data is simulated

The dataset only holds the final state of each booking. `ingestion/booking_system.py` rebuilds when each booking was made and when its status last changed, so the pipeline can ask what is new on a given day. The outcome stays empty until the day it was known.

Limitation: other details that may have changed over time, such as the assigned room, always show their final value.

## Data

119,390 bookings from two hotels in Portugal, with arrivals from July 2015 to August 2017.

Source: Antonio, N., de Almeida, A. and Nunes, L. (2019), [Hotel booking demand datasets](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6297060/), *Data in Brief*, 22. Downloaded from the [TidyTuesday copy](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11).

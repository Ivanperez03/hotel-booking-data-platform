# Hotel Booking Data Platform

An end-to-end data platform that takes hotel bookings from raw files to a cancellation prediction.

> **Status:** version 1 works from end to end on a local computer, from daily ingestion to the cancellation risk.

## Results at a glance

- **The model catches 80% of cancellations** on 22,136 bookings it had never seen, and 57% of its warnings are right. To do so it warns about 57% of the bookings, so the hotel starts with the highest risks.
- **The risk can be trusted.** Of the bookings with a risk between 70% and 80%, 79% were canceled.
- **Lead time matters most.** Only 10% of bookings made a week or less before arrival are canceled, against 57% of those made more than 180 days before.

![Share of canceled bookings for each level of risk](docs/risk.png)

See [how the model works](#cancellation-model) and its limits.

## Architecture

```mermaid
flowchart LR
    A[Bookings CSV] --> B[Daily ingestion<br/>dlt]
    B --> C[(Warehouse<br/>DuckDB)]
    C --> D[Models and quality tests<br/>dbt]
    D --> E[Dashboard<br/>Streamlit]
    D --> F[Cancellation model<br/>LightGBM]
    G[Airflow] -. runs daily .-> B
    G -.-> D
    G -.-> F
```

## Roadmap

- [x] Project setup and dataset download
- [x] Daily ingestion
- [x] Models and data quality tests
- [x] Dashboard
- [x] Cancellation model
- [x] Daily orchestration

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

Go back to the project root, train the cancellation model and give a risk to each booking:

```bash
cd ..
uv run python ml/train.py
uv run python ml/predict.py
```

Open the dashboard at http://localhost:8501:

```bash
uv run streamlit run dashboard/app.py
```

Run the code tests from the project root with `uv run pytest`.

To run everything automatically each day, see [Daily orchestration](#daily-orchestration).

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
| `dashboard/views/` | One file per page: overview, cancellations, revenue, occupancy and cancellation risk |
| `dashboard/data.py` | Queries to the gold tables and the predictions |
| `dashboard/charts.py` | Charts |
| `dashboard/ui.py` | Style, cards and filters shared by the pages |
| `.streamlit/config.toml` | Theme, server and security settings |

The dashboard opens the warehouse in read-only mode, shows no personal data, and is only reachable from the computer that runs it. It has no login, so add one before publishing it.

## Cancellation model

A LightGBM model gives each booking a risk of being canceled, so the hotel knows who to call first.

It learns from arrivals before May 2017 and is checked with the 22,136 that came later:

| Measure | Always answering "not canceled" | Model, with the limit of 0.4 |
|---|---|---|
| Accuracy | 59% | 67% |
| Cancellations caught | 0% | 80% |

The hotel is warned when the risk is above 0.4. This limit was chosen by comparing three values, because an empty room costs more than an extra call:

| Limit | Cancellations caught | Warnings that were right |
|---|---|---|
| 0.5 | 53% | 67% |
| **0.4** | **80%** | **57%** |
| 0.3 | 86% | 54% |

The dashboard lists the bookings to call, with the highest risk first:

![List of bookings to call, sorted by cancellation risk](docs/calls.png)

What the model looks at the most:

| Information | Weight |
|---|---|
| Lead time (days between booking and arrival) | 39% |
| Market segment (online agency, groups, corporate...) | 18% |
| Average daily rate | 16% |
| Customer type | 14% |
| Nights | 5% |
| Hotel | 4% |
| Channel, adults, children and babies | 4% |

**Avoiding data leakage.** The model only uses what the hotel knows on the day of the booking:

- `reservation_status` and `updated_on` are left out because they reveal the outcome.
- `deposit_type` is left out because it includes payments made after the booking. Without it, accuracy goes from 71% to 70% (with the default limit of 0.5).
- `country` is left out because hotels often correct it at check-in, which canceled bookings never reach.

**Limits of these results.** The three limits were compared on the same bookings used to check the model, so the results may be slightly optimistic. The highest risks are mostly group bookings, where an agency cancels many rooms at once.

## Daily orchestration

Airflow runs the pipeline every day at midnight. Each task starts only if the previous one succeeded:

`load_bookings` → `transform` → `predict`

![Airflow page with the three daily tasks in green](docs/airflow.png)

- **Which day it loads:** the day that has just ended, so no booking made late at night is missed.
- **If a task fails:** it is retried twice, five minutes apart. The next tasks do not run, so no risk is calculated from incomplete data.
- **Running a day again is safe:** bookings are merged by identifier and date, so nothing is duplicated.
- **Training is not part of the daily run:** the saved model is reused until `ml/train.py` is run again.

Airflow is installed in its own environment, because its many dependencies could clash with those of the project:

```bash
uv venv ~/airflow-venv --python 3.12
uv pip install --python ~/airflow-venv/bin/python "apache-airflow==3.4.1" \
  --constraint https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-3.12.txt
```

Start it from the project root, on Linux, macOS or WSL, after training the model once:

```bash
export PATH="$HOME/airflow-venv/bin:$PATH"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/orchestration/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__API__HOST=127.0.0.1
airflow standalone
```

Open http://localhost:8080 with the user `admin` and the password shown in the terminal, and switch on `hotel_bookings`.

The dataset ends in September 2017, so today's runs find no new bookings. To run the pipeline as if it were a day with data:

```bash
airflow dags test hotel_bookings 2017-08-16
```

## How daily data is simulated

The dataset only holds the final state of each booking. `ingestion/booking_system.py` rebuilds when each booking was made and when its status last changed, so the pipeline can ask what is new on a given day. The outcome stays empty until the day it was known.

Other details that may have changed over time, such as the assigned room, always show their final value.

## Known limitations

- Everything runs on one computer, so the daily run only happens while it is on and Airflow is open.
- The dataset does not say how many rooms each hotel has, so occupancy is a number of rooms, not a percentage.
- The source has no booking identifier. 31,994 rows are exact copies of another row, and there is no way to tell whether they are errors or separate bookings, so all of them are kept.

## Data

119,390 bookings from two hotels in Portugal, with arrivals from July 2015 to August 2017.

Source: Antonio, N., de Almeida, A. and Nunes, L. (2019), [Hotel booking demand datasets](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6297060/), *Data in Brief*, 22. Downloaded from the [TidyTuesday copy](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11).

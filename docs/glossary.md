# Business glossary

What each term means in this project. The technical detail of every column is in the dbt files: [`bookings`](../transform/models/silver/schema.yml) and [gold tables](../transform/models/gold/schema.yml).

| Term | Meaning |
|---|---|
| **Booking** | One reservation made by a customer, identified by `booking_id`. |
| **Booking version** | How a booking looked on a given date. A booking has a new version each time it changes. |
| **Valid booking** | A booking whose data passes every quality rule. It may be canceled: a cancellation is a normal outcome, not an error. |
| **Quarantined booking** | A booking that breaks at least one quality rule. It is set aside with the reason, never deleted, and is left out of every metric. |
| **Canceled booking** | A booking the customer canceled, or a no-show (the customer never arrived). |
| **Cancellation rate** | Canceled bookings divided by all valid bookings, as a percentage. |
| **Stay** | A valid booking that was not canceled. |
| **Revenue** | Nights multiplied by the average daily rate, for stays only. It is counted in full in the month of arrival, even if the stay ends in the next month. |
| **Occupied room** | One room used for one night. The departure day does not count, because nobody sleeps there that night. |
| **Cancellation risk** | Probability, from 0 to 1, that a booking will be canceled. The model gives it with what the hotel knows on the day of the booking. |
| **Warning** | A booking with a risk above 0.4. The hotel should call the customer. |
| **Channel** | How the booking reached the hotel: travel agencies and tour operators (`TA/TO`), `Direct`, `Corporate` or `GDS` (global distribution systems used by agents). |

## Quality rules

| Reason | Rule broken |
|---|---|
| `negative price` | The average daily rate is below 0 |
| `price too high` | The average daily rate is above 5,000 |
| `no guests` | There are no adults, children or babies |
| `no nights` | The stay has fewer than 1 night |

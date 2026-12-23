select
    distribution_channel,
    count(*) as bookings,
    count(*) filter (is_canceled) as canceled_bookings,
    round(100.0 * count(*) filter (is_canceled) / count(*), 1) as cancellation_rate
from {{ ref('bookings') }}
group by distribution_channel
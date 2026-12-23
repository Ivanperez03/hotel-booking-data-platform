with occupied_nights as (
    select
        hotel,
        unnest(range(arrival_date, arrival_date + nights, interval 1 day))::date as night
    from {{ ref('bookings') }}
    where not is_canceled
)

select
    hotel,
    night,
    count(*) as occupied_rooms
from occupied_nights
group by hotel, night
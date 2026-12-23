select
    hotel,
    date_trunc('month', arrival_date)::date as arrival_month,
    count(*) as stays,
    sum(nights) as nights_sold,
    sum(average_daily_rate * nights) as revenue
from {{ ref('bookings') }}
where not is_canceled 
group by hotel, arrival_month
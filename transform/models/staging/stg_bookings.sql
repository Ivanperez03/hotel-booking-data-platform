with typed as (
    select
        booking_id,
        hotel,
        booked_on,
        make_date(
            arrival_date_year::int,
            month(strptime(arrival_date_month, '%B')),
            arrival_date_day_of_month::int
        ) as arrival_date,
        lead_time::int as lead_time_days,
        stays_in_weekend_nights::int + stays_in_week_nights::int as nights,
        adults::int as adults, 
        children::int as children, 
        babies::int as babies,
        adr::decimal(10, 2) as average_daily_rate,
        is_canceled::boolean as is_canceled,
        country,
        market_segment,
        distribution_channel,
        deposit_type,
        customer_type,
        reservation_status,
        updated_on
    from {{ source('raw', 'bookings') }}
),

latest as (
    select
        *,
        row_number() over (
            partition by booking_id
            order by updated_on desc
        ) as version_rank
    from typed
)

select
    * exclude (version_rank),
    nullif(concat_ws('; ',
        case when average_daily_rate < 0 then 'negative price' end,
        case when average_daily_rate > 5000 then 'price too high' end, 
        case when adults + babies + coalesce(children, 0) < 1 then 'no guests' end, 
        case when nights < 1 then 'no nights' end 
    ), '') as rejection_reason
from latest
where version_rank = 1
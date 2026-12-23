with counts as (
    select
        (select count(distinct booking_id) from {{ source('raw', 'bookings') }}) as received,
        (select count(*) from {{ ref('bookings') }}) as valid,
        (select count(*) from {{ ref('quarantined_bookings') }}) as quarantined
)

select *
from counts
where valid + quarantined <> received
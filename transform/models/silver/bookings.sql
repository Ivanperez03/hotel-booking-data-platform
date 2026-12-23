select * exclude (rejection_reason)
from {{ ref('stg_bookings') }}
where rejection_reason IS NULL
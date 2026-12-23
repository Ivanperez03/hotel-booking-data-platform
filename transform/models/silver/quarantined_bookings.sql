select * 
from {{ ref('stg_bookings') }}
where rejection_reason IS NOT NULL
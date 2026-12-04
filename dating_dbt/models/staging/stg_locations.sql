select
    location_id,
    city,
    region,
    country
from {{ source('raw_dating', 'locations') }}

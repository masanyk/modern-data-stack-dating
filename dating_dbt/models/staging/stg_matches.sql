select
    match_id,
    profile_id_1,
    profile_id_2,
    cast(matched_at as timestamp)   as matched_at,
    status
from {{ source('raw_dating', 'matches') }}

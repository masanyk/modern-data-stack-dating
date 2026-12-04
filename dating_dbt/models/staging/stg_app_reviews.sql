select
    review_id,
    profile_id,
    rating,
    coalesce(comment, '(без коментаря)')    as comment,
    cast(review_date as timestamp)          as reviewed_at
from {{ source('raw_dating', 'app_reviews') }}
where rating between 1 and 5

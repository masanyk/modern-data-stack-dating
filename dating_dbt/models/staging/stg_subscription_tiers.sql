-- Додаткове завдання ЛР2 (аналог stg_products): перейменування,
-- приведення типів і фільтрація некоректних цін
with source as (
    select * from {{ source('raw_dating', 'subscription_tiers') }}
)

select
    tier_id,
    tier_name,
    cast(monthly_price as numeric(10, 2))   as monthly_price,
    daily_likes_limit,
    can_see_who_liked
from source
where monthly_price >= 0

with profiles as (
    select * from {{ ref('stg_profiles') }}
),
locations as (
    select * from {{ ref('stg_locations') }}
),
tiers as (
    select * from {{ ref('stg_subscription_tiers') }}
)

select
    p.profile_id,
    p.full_name,
    p.email,
    p.gender,
    p.birth_date,
    p.age,
    p.registration_date,
    l.city,
    l.region,
    t.tier_name,
    t.monthly_price
from profiles p
left join locations l on p.location_id = l.location_id
left join tiers t     on p.tier_id = t.tier_id

with source as (
    select * from {{ source('raw_dating', 'profiles') }}
),

deduplicated as (
    -- прибираємо ~5% дублікатів, залишаючи один рядок на profile_id
    select
        *,
        row_number() over (partition by profile_id order by registration_date) as rn
    from source
)

select
    profile_id,
    full_name,
    -- заповнюємо відсутні email
    coalesce(email, 'unknown@example.com')      as email,
    email is not null                           as has_email,
    gender,
    cast(birth_date as date)                    as birth_date,
    date_part('year', age(current_date, cast(birth_date as date)))::int as age,
    location_id,
    tier_id,
    cast(registration_date as date)             as registration_date
from deduplicated
where rn = 1

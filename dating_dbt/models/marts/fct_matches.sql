with matches as (
    select * from {{ ref('stg_matches') }}
),
profiles as (
    select * from {{ ref('stg_profiles') }}
),
tiers as (
    select * from {{ ref('stg_subscription_tiers') }}
),
messages as (
    select match_id, count(*) as messages_count
    from {{ ref('stg_messages_sent') }}
    group by match_id
)

select
    m.match_id,
    m.profile_id_1,
    m.profile_id_2,
    m.matched_at,
    m.status,
    coalesce(msg.messages_count, 0)             as messages_count,
    -- Додаткове завдання ЛР2 (аналог total_amount = quantity * price):
    -- сумарна місячна вартість підписок обох учасників метчу
    t1.monthly_price + t2.monthly_price         as total_subscription_value
from matches m
-- inner join гарантує цілісність даних: тільки метчі між існуючими профілями
join profiles p1 on m.profile_id_1 = p1.profile_id
join profiles p2 on m.profile_id_2 = p2.profile_id
join tiers t1    on p1.tier_id = t1.tier_id
join tiers t2    on p2.tier_id = t2.tier_id
left join messages msg on m.match_id = msg.match_id

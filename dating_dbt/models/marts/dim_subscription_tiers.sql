-- Додаткове завдання ЛР2 (аналог dim_products)
select * from {{ ref('stg_subscription_tiers') }}

with messages as (
    select * from {{ ref('stg_messages_sent') }}
),
profiles as (
    select profile_id from {{ ref('stg_profiles') }}
)

select
    msg.message_id,
    msg.match_id,
    msg.sender_profile_id,
    msg.receiver_profile_id,
    msg.sent_at,
    msg.message_length,
    msg.is_read
from messages msg
join profiles s on msg.sender_profile_id = s.profile_id
join profiles r on msg.receiver_profile_id = r.profile_id

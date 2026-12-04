select
    message_id,
    match_id,
    sender_profile_id,
    receiver_profile_id,
    cast(sent_at as timestamp)  as sent_at,
    message_length,
    is_read
from {{ source('raw_dating', 'messages_sent') }}

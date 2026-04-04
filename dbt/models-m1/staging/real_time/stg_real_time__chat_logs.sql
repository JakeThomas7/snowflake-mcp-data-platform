with source as (
    select * from {{ source('real_time', 'chat_logs_raw') }}
)
select
    -- Basic extraction of the MongoDB JSON, you can add more fields if you'd like
    raw:_id::string as chat_id,
    raw:last_modified::timestamp as last_modified,
    raw
from source

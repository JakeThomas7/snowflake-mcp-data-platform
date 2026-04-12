with source as (
    select * from {{ source('web_analytics', 'web_analytics_raw') }}
),

renamed as (
    select
        customer_id::string as customer_id,
        product_id::string as product_id,
        session_id::string as session_id,
        page_url::string as page_url,
        event_type::string as event_type,
        convert_timezone('UTC', event_timestamp::timestamp) as event_timestamp_utc,
        _loaded_at::timestamp as dbt_loaded_at,
        _file_name::string as file_name
    from source
)

select * from renamed

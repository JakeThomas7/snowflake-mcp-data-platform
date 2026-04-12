with events as (
    select * from {{ ref('stg_web_analytics') }}
),

customers as (
    select * from {{ ref('stg_adventure_db__customers') }}
),

enriched as (
    select
        e.customer_id,
        e.product_id,
        e.session_id,
        e.page_url,
        e.event_type,
        e.event_timestamp_utc,
        c.full_name as customer_name,
        c.city as customer_city,
        c.state_province as customer_state_province,
        c.country_region as customer_country_region
    from events e
    left join customers c
        on e.customer_id = c.customer_id
)

select * from enriched

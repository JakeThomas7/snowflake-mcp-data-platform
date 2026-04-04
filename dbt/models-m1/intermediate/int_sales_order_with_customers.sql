with sales_orders as (
    select * from {{ ref('stg_ecom__sales_orders') }}
),
customers as (
    select * from {{ ref('stg_adventure_db__customers') }}
)
select
    o.sales_order_id,
    o.order_date,
    o.sub_total,
    o.tax_amt,
    o.freight,
    o.total_due,
    c.customer_id,
    c.full_name as customer_name,
    c.city as customer_city,
    c.state_province as customer_state,
    c.country_region as customer_country
from sales_orders o
left join customers c
    on o.customer_id = c.customer_id

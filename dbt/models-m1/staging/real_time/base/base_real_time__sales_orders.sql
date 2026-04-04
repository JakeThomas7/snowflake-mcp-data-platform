with orders as (
    select * from {{ source('real_time', 'orders_raw') }}
),
details as (
    select
        sales_order_id,
        -- The ARRAY_AGG "Reverse Flatten" Trick
        ARRAY_AGG(
            OBJECT_CONSTRUCT(
                'SalesOrderDetailID', sales_order_detail_id,
                'CarrierTrackingNumber', carrier_tracking_number,
                'OrderQty', order_qty,
                'ProductID', product_id,
                'SpecialOfferID', special_offer_id,
                'UnitPrice', unit_price,
                'UnitPriceDiscount', unit_price_discount,
                'LineTotal', line_total,
                'ModifiedDate', last_modified
            )
        ) as order_details
    from {{ source('real_time', 'order_details_raw') }}
    group by sales_order_id
)

-- Now we must strictly match the format and column order of the original base_ecom__sales_orders
select
    o.sales_order_id::string as sales_order_id,
    o.customer_id::string as customer_id,
    o.account_number::string as account_number,
    TRY_CAST(o.bill_to_address_id AS number) as bill_to_address_id,
    o.comment::string as comment,
    o.credit_card_approval_code::string as credit_card_approval_code,
    TRY_CAST(o.credit_card_id AS number) as credit_card_id,
    TRY_CAST(o.currency_rate_id AS number) as currency_rate_id,
    NULL::string as delivery_estimate,
    o.due_date::timestamp as due_date,
    o.freight::float as freight,
    o.last_modified::date as modified_date,
    o.online_order_flag::integer as online_order_flag,
    o.order_date::timestamp as order_date,
    d.order_details::variant as order_details,
    o.purchase_order_number::string as purchase_order_number,
    o.revision_number::number as revision_number,
    o.sales_order_number::string as sales_order_number,
    TRY_CAST(o.sales_person_id AS number) as sales_person_id,
    o.ship_date::timestamp as ship_date,
    TRY_CAST(o.ship_method_id AS number) as ship_method_id,
    TRY_CAST(o.ship_to_address_id AS number) as ship_to_address_id,
    TRY_CAST(o.status AS number) as status,
    o.sub_total::float as sub_total,
    o.tax_amt::float as tax_amt,
    TRY_CAST(o.territory_id AS number) as territory_id,
    o.total_due::float as total_due
from orders o
left join details d
  on o.sales_order_id = d.sales_order_id

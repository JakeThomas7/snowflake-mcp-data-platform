-- Testig Queries
USE WAREHOUSE LEMUR_WH;
USE DATABASE LEMUR_DB;
USE SCHEMA RAW_EXT;
SELECT COUNT(*) FROM raw_ext.orders_raw;
SELECT COUNT(*) FROM raw_ext.order_details_raw;
SELECT COUNT(*) FROM raw_ext.chat_logs_raw;

LIST @orders_stage;
LIST @order_details_stage;
LIST @chat_stage;

SELECT COUNT(*), MIN(event_timestamp), MAX(event_timestamp) FROM RAW_EXT.web_analytics_raw;
SELECT * FROM RAW_EXT.web_analytics_raw;

SELECT COUNT(*) FROM dbt_dev.stg_web_analytics;
SELECT * FROM dbt_dev.int_web_analytics_with_customers LIMIT 10;

-- Example queries to calculate metrics
SELECT COUNT(*) as total_customers FROM dbt_prod.stg_adventure_db__customers;
SELECT COUNT(*) as total_web_events FROM dbt_prod.stg_web_analytics;
SELECT COUNT(*) as total_email_campaigns FROM dbt_prod.stg_ecom__email_campaigns;


-- Pipeline latency (difference between source timestamp and warehouse load time)
-- Test coverage (count of dbt tests)
-- Availability (check dbt Cloud run history)

SELECT COUNT(*) FROM is566.old_mktg.sales_order_raw;
SELECT COUNT(*) FROM is566.adventure_prod_db.customer_prod_db;
SELECT COUNT(*) FROM LEMUR_DB.RAW_EXT.chat_logs_raw;

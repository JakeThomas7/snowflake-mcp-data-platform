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

-- testing dbt changes
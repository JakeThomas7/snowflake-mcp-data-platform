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
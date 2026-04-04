# etl/load.py
import os
import time
import tempfile

def upload_dataframe_to_stage(df, label, stage_name, run_time, file_format="csv"):
    from utils.connections import get_snowflake_connection

    filename = f"{label}_{run_time.strftime('%Y%m%d_%H%M%S')}.{file_format}"
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = os.path.join(tmpdir, filename)

        if file_format == "csv":
            df.to_csv(file_path, index=False, na_rep='')
        elif file_format == "json":
            df.to_json(file_path, orient="records", lines=True)
        else:
            raise ValueError("Unsupported file format for Snowflake upload.")

        print(f"Uploading {filename} to Snowflake stage {stage_name}")

        SNOWFLAKE_SCHEMA=os.getenv("SNOWFLAKE_SCHEMA")

        conn = get_snowflake_connection()
        cs = conn.cursor()
        try:
            cs.execute(f"CREATE SCHEMA IF NOT EXISTS {SNOWFLAKE_SCHEMA};")
            cs.execute(f"CREATE STAGE IF NOT EXISTS {stage_name};")
            cs.execute(f"PUT file://{file_path} @{stage_name}/ OVERWRITE = TRUE")
        finally:
            cs.close()
            conn.close()


def copy_stage_to_table(stage_name, table_name, file_format="CSV", connection=None):
    import time
    start_time = time.time()
    metrics = {"rows_copied": 0, "rows_skipped": 0, "execution_time_sec": 0, "status": "success", "error_message": None}
    
    try:
        cs = connection.cursor()
        if file_format.upper() == 'CSV':
            copy_sql = f"""COPY INTO {table_name} FROM @{stage_name}/ FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1 FIELD_OPTIONALLY_ENCLOSED_BY = '"')"""
        else:
            copy_sql = f"""COPY INTO {table_name} FROM (SELECT $1 FROM @{stage_name}/) FILE_FORMAT = (TYPE = JSON)"""
            
        cs.execute(copy_sql)
        for row in cs.fetchall():
            metrics["rows_copied"] += row[3] 
            metrics["rows_skipped"] += row[5] 
        cs.close()
    except Exception as e:
        metrics["status"] = "error"
        metrics["error_message"] = str(e)
        
    metrics["execution_time_sec"] = round(time.time() - start_time, 2)
    return metrics

def clean_stage(stage_name, connection=None):
    import time
    start_time = time.time()
    metrics = {"files_removed": 0, "execution_time_sec": 0, "status": "success", "error_message": None}
    
    try:
        cs = connection.cursor()
        cs.execute(f"REMOVE @{stage_name}/")
        metrics["files_removed"] = len(cs.fetchall())
        cs.close()
    except Exception as e:
        metrics["status"] = "error"
        metrics["error_message"] = str(e)
        
    metrics["execution_time_sec"] = round(time.time() - start_time, 2)
    return metrics


def setup_raw_tables(connection):
    """Automates creation of the raw tables if they don't exist."""
    print("Ensuring raw tables exist in Snowflake...")
    
    table_queries = [
        """
        CREATE TABLE IF NOT EXISTS orders_raw (
            sales_order_id VARCHAR, revision_number INT, status VARCHAR,
            online_order_flag BOOLEAN, sales_order_number VARCHAR,
            purchase_order_number VARCHAR, account_number VARCHAR,
            customer_id VARCHAR, sales_person_id VARCHAR, territory_id VARCHAR,
            bill_to_address_id VARCHAR, ship_to_address_id VARCHAR, ship_method_id VARCHAR,
            credit_card_id VARCHAR, credit_card_approval_code VARCHAR, currency_rate_id VARCHAR,
            sub_total DECIMAL(18, 2), tax_amt DECIMAL(18, 2), freight DECIMAL(18, 2),
            total_due DECIMAL(18, 2), comment VARCHAR, due_date TIMESTAMP,
            order_date TIMESTAMP, ship_date TIMESTAMP, last_modified TIMESTAMP
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS order_details_raw (
            sales_order_detail_id VARCHAR, sales_order_id VARCHAR,
            carrier_tracking_number VARCHAR, order_qty INT, product_id VARCHAR,
            special_offer_id VARCHAR, unit_price DECIMAL(18, 2),
            unit_price_discount DECIMAL(18, 2), line_total DECIMAL(18, 2),
            last_modified TIMESTAMP
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS chat_logs_raw (
            raw VARIANT
        );
        """
    ]
    
    cs = connection.cursor()
    try:
        for query in table_queries:
            cs.execute(query)
    finally:
        cs.close()


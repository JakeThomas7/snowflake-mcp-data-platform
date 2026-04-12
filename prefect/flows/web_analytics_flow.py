import os
import csv
import json
import uuid
import time
from datetime import datetime, timezone

import requests
import pandas as pd
import snowflake.connector
from dotenv import load_dotenv

from prefect import flow, task, get_run_logger

# Load environment variables from the .env file in the workspace
load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

def get_snowflake_conn():
    """Helper function to return a connected Snowflake cursor."""
    return snowflake.connector.connect(
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH"),
        database=os.environ.get("SNOWFLAKE_DATABASE", "ADVENTURE_DB"),
        schema=os.environ.get("SNOWFLAKE_SCHEMA", "RAW_EXT"),
        role=os.environ.get("SNOWFLAKE_ROLE", "SYSADMIN")
    )


@task(retries=3, retry_delay_seconds=10)
def get_last_event_timestamp() -> str:
    """
    Fetch the maximum event_timestamp from the web_analytics_raw table to
    support incremental API data extraction.
    """
    logger = get_run_logger()
    try:
        conn = get_snowflake_conn()
        cur = conn.cursor()
        # Querying max timestamp from RAW_EXT.web_analytics_raw
        cur.execute("SELECT MAX(event_timestamp) FROM RAW_EXT.web_analytics_raw")
        result = cur.fetchone()
        
        if result and result[0]:
            # result[0] is typically a datetime object if fetched via connector
            dt = result[0]
            last_timestamp = dt.isoformat()
            if not last_timestamp.endswith("Z") and "+" not in last_timestamp:
                last_timestamp += "Z"
            logger.info(f"Last event timestamp found in Snowflake: {last_timestamp}")
            return last_timestamp
            
        logger.info("No max timestamp found, falling back to full extraction or default window.")
        return None
    except Exception as e:
        logger.warning(f"Failed to fetch last timestamp, defaulting to None (table may not exist yet): {e}")
        return None
    finally:
        if 'conn' in locals():
            conn.close()


@task(retries=5, retry_delay_seconds=10)
def extract_events(since_timestamp: str = None) -> list:
    """
    Fetch incremental web analytics data from the API endpoint.
    Automatically handles 5xx and 429 timeouts via backoff decorators.
    """
    logger = get_run_logger()
    url = f"{API_BASE_URL}/analytics/clickstream"
    
    params = {}
    if since_timestamp:
        params["since"] = since_timestamp
        
    logger.info(f"Extracting clickstream events since {since_timestamp}")
    
    response = requests.get(url, params=params, timeout=30)
    
    if response.status_code == 429:
        logger.warning("Rate limited (429). Task retries will govern backoff.")
        response.raise_for_status()

    # Throw exception gracefully for any other HTTP errors
    response.raise_for_status()
    
    events = response.json()
    logger.info(f"Successfully requested data, retrieved {len(events)} events.")
    return events


@task
def transform_to_csv(events: list) -> str:
    """
    Processes JSON array responses, deduplicates natively,
    renames timestamp->event_timestamp, strings, then exports to a temporary CSV.
    """
    logger = get_run_logger()
    if not events:
        return None
        
    df = pd.DataFrame(events)
    
    logger.info(f"Initial raw payload row count: {len(df)}")
    
    # Adhere strictly to Snowflake API mapping mapping
    if "timestamp" in df.columns:
        df = df.rename(columns={"timestamp": "event_timestamp"})
        
    # Standard Deduplication
    df = df.drop_duplicates()
    logger.info(f"Deduplicated resulting count: {len(df)}")
    
    # Ensure strict column ordering to prevent Snowflake misalignment
    expected_cols = ["customer_id", "product_id", "session_id", "page_url", "event_type", "event_timestamp"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = None
    df = df[expected_cols]

    # Store to local temporary file (so PUT command works nicely)
    temp_filename = f"/tmp/web_analytics_{uuid.uuid4().hex}.csv"
    
    # Ensure headers match Target mapping, avoid Index
    df.to_csv(temp_filename, index=False, quoting=csv.QUOTE_MINIMAL)
    logger.info(f"Wrote standard CSV to temp path: {temp_filename}")
    return temp_filename


@task(retries=2, retry_delay_seconds=15)
def load_events_to_snowflake(csv_path: str):
    """
    Puts the temporary CSV mapping into the corresponding Snowflake internal
    stage, runs the COPY INTO process utilizing the agreed pattern, and
    cleans up both stage artifacts and local CSVs successfully.
    """
    logger = get_run_logger()
    
    if not csv_path or not os.path.exists(csv_path):
        logger.info("No CSV file to load, gracefully skipping.")
        return
        
    basename = os.path.basename(csv_path)
    stage_path = "@RAW_EXT.WEB_ANALYTICS_STAGE"
    
    try:
        conn = get_snowflake_conn()
        cur = conn.cursor()
        
        # 1. PUT explicitly generated temp CSV into Internal Stage
        logger.info(f"Snowflake PUT execution for file: {basename} into {stage_path}")
        cur.execute(f"PUT file://{csv_path} {stage_path} auto_compress=TRUE")
        
        # 2. Fire mapping procedure for table mapping. GZ appended automatically via auto_compress
        logger.info("Triggering COPY INTO execution mapping from stage")
        copy_sql = f"""
            COPY INTO RAW_EXT.web_analytics_raw (customer_id, product_id, session_id, page_url, event_type, event_timestamp, _file_name)
            FROM (
                SELECT $1, $2, $3, $4, $5, $6, METADATA$FILENAME
                FROM {stage_path}/{basename}.gz
            )
            FILE_FORMAT = (TYPE='CSV', SKIP_HEADER=1)
        """
        cur.execute(copy_sql)
        res = cur.fetchone()
        logger.info(f"COPY INTO result: {res}")
        
    except Exception as e:
        logger.error(f"Failed Snowflake Data load stage: {e}")
        raise e
        
    finally:
        # 3. Clean up the Stage File irrespective of crash mappings
        try:
            logger.info("Removing isolated artifacts from internal stage.")
            cur.execute(f"REMOVE {stage_path} pattern='.*{basename}.*'")
        except Exception as e:
            logger.warning(f"Could not easily purge mapping artifacts: {e}")
            
        if 'conn' in locals():
            conn.close()
            
        logger.info("Scrubbing temp system files.")
        if os.path.exists(csv_path):
            os.remove(csv_path)


@flow(name="Web Analytics Pipeline")
def web_analytics_flow():
    """
    Master flow orchestrator binding the logical steps required for Task 2.
    """
    logger = get_run_logger()
    logger.info("Initiating dynamic data pipeline logic loop.")
    
    last_timestamp = get_last_event_timestamp()
    events = extract_events(since_timestamp=last_timestamp)
    
    if not events:
        logger.info("Extraction yield is zero. Ending gracefully.")
        return
        
    csv_file_path = transform_to_csv(events)
    if csv_file_path:
        load_events_to_snowflake(csv_file_path)
        
    logger.info("Pipeline successful execution frame complete.")

if __name__ == "__main__":
    web_analytics_flow()

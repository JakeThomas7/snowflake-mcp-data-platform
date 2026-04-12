# Product Requirements Document: Web Analytics Clickstream API Ingestion

---

## 1. Problem Statement

Adventure Works needs visibility into customer browsing behavior on its website to evaluate the customer funnel and map browsing activities to sales. The web analytics data currently only exists via a REST API, providing clickstream events. By integrating this clickstream data into our Snowflake data warehouse, data analysts can tie these actions (page views, clicks, etc.) directly to subsequent downstream purchases.

---

## 2. Desired Outcome

A robust, orchestrated Prefect 2.0 flow is established that seamlessly pulls web analytics data from the `/analytics/clickstream` REST API incrementally. It processes the JSON payloads, deduplicates them, renames the `timestamp` field to `event_timestamp`, and properly maps the data types. The cleaned data stream is serialized into a CSV, uploaded to an internal Snowflake stage (`RAW_EXT.WEB_ANALYTICS_STAGE`), and loaded into Snowflake's `RAW_EXT.web_analytics_raw` table using `COPY INTO` with a `TYPE='CSV', SKIP_HEADER=1` format. The pipeline cleans up its staged files afterward and reports summary execution statistics.

---

## 3. Acceptance Criteria

- [x] Flow successfully connects to the Web Analytics API and retrieves event data.
- [x] Flow supports incremental data loading using the `?since=` query parameter based on the last successful pull's maximum `event_timestamp` (ISO 8601 string).
- [x] Data is type-cast correctly (timestamps as TIMESTAMP, IDs as integers or string correctly) and the API `timestamp` property is renamed to `event_timestamp`.
- [x] Null properties are gracefully handled, and any identical duplicate records are deduped.
- [x] Data lands properly in `RAW_EXT.WEB_ANALYTICS_STAGE` via a file staging command (`PUT`).
- [x] The `COPY INTO` command reliably pulls the temporary stage data into `web_analytics_raw` using `FILE_FORMAT = (TYPE='CSV', SKIP_HEADER=1)`.
- [x] Staged temporary files in Snowflake are cleaned up (deleted) after a successful load.
- [x] Flow gracefully handles API errors: Retries with exponential backoff for HTTP 429 (Rate Limit) and HTTP 5xx (Server Errors).
- [x] Execution effectively logs meaningful summary statistics detailing the total records fetched, records cleaned, and ultimately loaded.

---

## 4. Technical Constraints

- **Orchestration framework:** Prefect 2.0+
- **Target warehouse:** Snowflake (Connecting using credentials from environment variables)
- **Loading pattern:** Upload to internal stage `@WEB_ANALYTICS_STAGE`, then `COPY INTO` raw table
- **Environment:** Must leverage `API_BASE_URL` defined in the `.env` settings file.
- **Containerization:** Must naturally run in Docker, fully integrated with the predefined Docker Compose stack (`web-analytics-flow` service).
- **Error handling:** Must securely check `response.raise_for_status()` and manage HTTP 422, 429, and 5xx exceptions safely.
- **Scheduling:** Standard configurable interval.

---

## 5. Data Schema

### API Response Schema (Expected)

| Field | Type | Description | Nullable? |
|-------|------|-------------|-----------|
| `customer_id` | integer | Adventure Works customer ID (11,000 – 30,118). Will join to `stg_adventure_db__customers`. | No |
| `product_id` | integer | Adventure Works product ID (707 – 999). Will join to `stg_adventure_db__products`. | No |
| `session_id` | string | Unique browsing session (sess_ + 12 hex chars) | No |
| `page_url` | string | URL of the page the customer interacted with | No |
| `event_type` | string | One of: "page_view", "click", "add_to_cart", "purchase" | No |
| `timestamp` | string | ISO 8601 UTC datetime | No |

### Target Table Schema (Snowflake)

| Column | Type | Source |
|--------|------|--------|
| `customer_id` | INT | API `customer_id` |
| `product_id` | INT | API `product_id` |
| `session_id` | VARCHAR(255) | API `session_id` |
| `page_url` | VARCHAR(1000) | API `page_url` |
| `event_type` | VARCHAR(50) | API `event_type` |
| `event_timestamp` | TIMESTAMP_NTZ | API `timestamp` (renamed) |
| `_loaded_at` | TIMESTAMP_NTZ | Defaulted to CURRENT_TIMESTAMP in Snowflake |
| `_file_name` | VARCHAR(255) | Set during `COPY INTO` |

---

## 6. Testing Requirements

- [ ] Unit test: Python task logic handles empty JSON `[]` API response gracefully.
- [ ] Unit test: Cleansing step renames `timestamp` and drops identical duplicate events.
- [ ] Integration test: A local run of the Prefect flow verifies generated CSV structures are successfully hitting `@WEB_ANALYTICS_STAGE` with headers.
- [ ] Integration test: Connecting up to Snowflake results in non-zero counts of correctly formatted rows inside of `RAW_EXT.web_analytics_raw`.

---

## 7. Out of Scope

- Do **not** build the downstream dbt models (`stg_web_analytics`, `int_web_analytics`) for this data just yet.
- Do **not** modify the other running components (Mongo or PostgreSQL pipelines).
- Do **not** develop dashboards or advanced Snowflake views.

---

## 8. Questions and Assumptions

- **Assumption:** The pipeline safely assumes API endpoints return max ~50 events per 60 minutes, limiting batch size load naturally.
- **Assumption:** The API guarantees `event_type` is valid. Foreign key checks for `customer_id` might flag non-existent customers downstream but we explicitly load everything into Raw.
- **Future Integration:** Downstream dbt source definitions will need to establish source freshness checks on `event_timestamp` with a 2-4 hour threshold.

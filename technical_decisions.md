# Technical Decisions

> Documenting the key design decisions made across this data platform.

---

## Decision 1: Prefect Orchestration vs. Simple Cron Jobs

**Context:** We needed a way to run our Python extraction scripts reliably on an automated schedule.

**Decision:** Prefect was chosen as the orchestrator.

**Alternatives considered:**
- **Linux Cron Jobs:** Super simple to set up, but rejected because there's no UI. If an extraction failed, it would break downstream models silently.
- **Apache Airflow:** The industry standard, but rejected because the infrastructure setup is way too heavy for a project this size.

**Trade-offs:**
- **Pros:** Simple Python decorators, built-in retry logic if APIs fail, and a great dashboard to monitor runs.
- **Cons:** Requires a bit more learning and setup than a standard cron job.

**Rationale:** Prefect sits in the sweet spot. It gave us the reliable error-tracking we needed without drowning us in infrastructure setup like Airflow would.

---

## Decision 2: dbt MCP Server vs. Relying Only on Dashboards

**Context:** After getting the web and sales data into Snowflake, we had to decide how stakeholders would actually interact with it.

**Decision:** Deploying an open-source `dbt-mcp` server so AI agents can query the data.

**Alternatives considered:**
- **Static Dashboards Only:** Rejected as the *only* option because anytime a stakeholder has a slightly custom question, they have to wait for a data engineer to build a whole new chart for them.

**Trade-offs:**
- **Pros:** Users can ask an AI questions in English and get instant answers without writing SQL.
- **Cons:** Unpredictable Snowflake compute costs, and if our YAML documentation is bad, the AI will confidently give wrong answers.

**Rationale:** Exposing the data natively to an LLM solves the reporting bottleneck constraint and future-proofs the project as business intelligence shifts toward AI chatbots.

---

## Decision 3: Incremental Extraction vs. Full Table Scans

**Context:** Since we extract data from PostgreSQL on a recurring schedule, we had to decide how much data to pull each time.

**Decision:** Watermark-based incremental extraction (only pulling rows where the `last_modified` date is new).

**Alternatives considered:**
- **Full Table Scans:** Running `SELECT *` every cycle. Rejected because it wastes tons of compute power re-pulling historical data we already have securely in Snowflake.
- **Change Data Capture (CDC):** Super efficient, but rejected because setting up logical replication on the database is too complicated for the current scope.

**Trade-offs:**
- **Pros:** Extremely efficient and keeps API/Database load low.
- **Cons:** Requires us to track the most recent timestamp carefully in our Python code so we don't accidentally skip rows.

**Rationale:** Watermarks strike the perfect balance between being highly efficient and being straightforward enough to implement and debug in a student capstone project.

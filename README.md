# Adventure Works Data Platform

> An end-to-end data platform that extracts from multiple sources, transforms in Snowflake using dbt and Prefect, and exposes data to both analysts and AI agents via the Model Context Protocol (MCP).

## Architecture

![Architecture](screenshots/architecture.png)

**Caption:** The pipeline orchestrates extractions from SQL, NoSQL, and REST APIs, loading data into Snowflake where dbt transforms it into intermediate layers exposed for AI consumption through the MCP server.

---

## Problem Statement

Adventure Works had siloed data trapped across a PostgreSQL database, MongoDB support logs, and a web analytics API. Business stakeholders couldn't easily see how web browsing behavior affected final sales and support tickets. This platform consolidates those silos into a unified Snowflake warehouse and gives AI agents direct access to query these cross-functional facts.

---

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Source Systems | PostgreSQL, MongoDB, REST API | Represents real-world diversity with relational schemas, unstructured JSON, and API streams. |
| Extraction | Python ETL Processor | Uses watermark timestamps for incremental loading, saving time and compute over full refreshes. |
| Warehouse | Snowflake | Separates compute from storage to save costs, and natively parses MongoDB's semi-structured JSON smoothly. |
| Transformation | dbt | The best tool for managing the DAG, enforcing data quality tests, and maintaining schema documentation. |
| Orchestration | Prefect | Provides robust retry logic, dependency management, and pipeline visibility over simple CRON jobs. |
| CI/CD | dbt Cloud + GitHub | Automatically triggers test runs on pull requests, ensuring production is never broken on deployment. |
| Agent Access | dbt MCP Server | Exposes our warehouse safely to AI agents, letting LLMs intuitively read our documentation and compile SQL. |
| Containerization | Docker Compose | Guarantees environmental reproducibility so anyone cloning this repo can boot it instantly. |

---

## Data Flow

**Ingestion:** Prefect orchestrates Python scripts to fetch updated records from our three sources. We push this into Snowflake internal stages and load it incrementally using watermark tracking to avoid duplicates.

**Transformation:** Once inside Snowflake, dbt takes over. Staging models (like `stg_web_analytics`) handle raw cleanup, casting dates, and parsing JSON. Intermediate models (like `int_web_analytics_with_customers`) execute the cross-source joins to construct solid reporting metrics.

**Serving:** The tested, documented facts feed downstream dashboards for analysts. Simultaneously, our local dbt MCP Server exposes the dbt manifest to AI workflows, allowing stakeholder chatbots to query our warehouse natively.

---

## Setup and Run

### Prerequisites
- Docker Desktop
- Snowflake account (trial works)
- Python 3.9+
- dbt Cloud account (free tier)

### Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/JakeThomas7/is-566-11-final-project-JakeThomas7-1.git
cd is-566-11-final-project-JakeThomas7-1

# 2. Configure environment
cp .env.sample .env
# Edit .env with your Snowflake credentials

# 3. Create raw tables in Snowflake
# Handled via running the `processor` via docker

# 4. Start core services
docker compose up -d

# 5. Run dbt models and tests
cd dbt
dbt build

# 6. Start the MCP server for agent access
docker compose up -d dbt-mcp

# 7. (Optional) Run the MCP demo script
cd mcp
uv sync
uv run python demo_client.py
```

### Environment Variables

| Variable | Description |
|----------|-------------|
| `SNOWFLAKE_ACCOUNT` | Full Snowflake account identifier |
| `SNOWFLAKE_USER` | Snowflake username |
| `SNOWFLAKE_PASSWORD` | Snowflake password |
| `SNOWFLAKE_WAREHOUSE` | Compute warehouse name (e.g., `COMPUTE_WH`) |
| `SNOWFLAKE_DATABASE` | Target database (e.g., `IS566`) |
| `SNOWFLAKE_ROLE` | Snowflake role (default: `ACCOUNTADMIN`) |

See `.env.sample` for the full list.

---

## Project Milestones

### Milestone 1: Core Pipeline
Configured the Python extraction pipeline targeting PostgreSQL and MongoDB, built fundamental Snowflake staging `.sql` tables, and implemented baseline dbt data quality tests.

### Milestone 2: Orchestration, Quality, and Agent-Assisted Development
Integrated Prefect orchestration to manage ingestion states dynamically. Broadened the extraction layer to pull REST API web analytics, and built intermediate cross-source models. Added CI/CD via dbt Cloud.

### Milestone 3: Agent Access and Portfolio
Built a data exploration layer by containerizing a dbt MCP server to bridge our warehouse to LLMs. Upgraded YAML documentation into explicit "agent-friendly" semantics, validating the setup with a Python demo script.

---

## Key Metrics

<!-- Run actual Snowflake queries to fill in these numbers. Do NOT estimate or guess. -->

| Metric | Value |
|--------|-------|
| Raw records processed per cycle | ~13,500 records (Batch) |
| Pipeline execution time | 19 seconds |
| dbt models | 18 |
| dbt tests | 26 |
| Test pass rate | 100% |
| Data sources integrated | 5 |
| Source tables | 13 |
| Models exposed via MCP | 18 |
| Source freshness SLA | Warn at 12 hours, Error at 24 hours |

---

## What I Learned

The biggest takeaway was how critical proper metadata is when designing pipelines for AI Agent interpretation. Building the extraction scripts was standard engineering, but converting staging tables into an AI-accessible framework forced me to clearly declare grain and foreign keys. This solidified that robust data engineering isn't just moving numbers—it's building semantic boundaries that external systems can confidently navigate.

---

## Future Improvements

- **Streaming Data Ingestion**: Transition from batch intervals to real-time event streaming (like Apache Kafka) for web analytics to monitor live metrics.
- **Strict Role-Based Access Control**: Harden the MCP server by creating read-only Snowflake roles dedicated entirely to the LLM agent to prevent any accidental access to PII.
- **Slackbot Integration**: Connect the MCP server to a Slack workspace so leadership can query live sales numbers daily from their normal chat tool without writing SQL.

---

## Technical Decisions

See [technical_decisions.md](technical_decisions.md) for detailed documentation of key architectural choices.

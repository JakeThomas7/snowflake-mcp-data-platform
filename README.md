[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/7Tkgt8hQ)
# Final Project

The always-up-to-date instructions for this assignment can be found [here](https://github.com/byu-is-566/is-566-11-final-project-instuctions). 

I'd recommend that you only access the instructions via the web so that you always have the latest copy.

Oh and **refresh often** so you don't miss updates.

---

## Milestone 2: Web Analytics Ingestion & Quality

### What I Built and Why
In this milestone, I expanded the existing data pipeline to incorporate a new data source: a customer clickstream Web Analytics REST API. Connecting browsing behavior onto existing sales history enables deep analysis into the complete customer funnel, tying page views explicitly back to downstream purchases.

### Platform Architecture

```mermaid
flowchart LR
    subgraph Data Sources
        API[REST API<br/>Web Analytics]
        PG[PostgreSQL<br/>Sales]
        Mongo[MongoDB<br/>Chat Logs]
    end

    subgraph Ingestion
        Prefect[Prefect Data Flow]
        Processor[Python Processor]
    end

    subgraph Snowflake Warehouse
        Raw[RAW_EXT Schema]
        Staging[Staging Models]
        Intermediate[Intermediate Models]
    end

    subgraph Transform & CI/CD
        dbt[dbt Cloud<br/>Scheduling & PR Tests]
    end

    API --> Prefect
    Prefect -->|Staging Upload| Raw
    
    PG --> Processor
    Mongo --> Processor
    Processor --> Raw

    Raw --> Staging
    Staging --> Intermediate
    
    dbt -. "Orchestrates Transformations" .-> Staging
    dbt -. "Runs Tests & Freshness" .-> Raw
```

### The Three Data Sources
With this expansion, our modern data platform is actively consolidating three distinct data streams natively:
1. **PostgreSQL** (Sales and transaction records)
2. **MongoDB** (Customer chat logs)
3. **REST API** (Web Analytics clickstream event activity)

### Data Quality Strategy
To rigorously guarantee upstream data consistency before it is merged into intermediate models:
- **Generic Tests:** Enforced `not_null` primary keys across all fields, `relationships` checks bridging event behaviors natively to the customer dimension, and an `accepted_values` rule strictly locking down allowable `event_type`s to prevent string pollution.
- **Source Freshness:** Configured a strict 12hr (`warn`) and 24hr (`error`) dbt evaluation boundary natively checking `event_timestamp`, preventing stale data failing silently downstream if our Prefect ingestion layer crashes.
- **Custom SQL Testing:** Integrated specific minimum-threshold row checks avoiding empty batch corruptions and robust rules running actively during GitHub PR CI/CD checks.

### Setup Instructions (Updated for Milestone 2)
To run the fully comprehensive pipeline stacks locally or remotely, tracking the orchestration properly requires configuring new backend parameters.
1. Uncomment and configure the following additions inside `.env` referencing `.env.sample`.
    - `API_BASE_URL`: Sets the target REST extraction domain.
    - `PREFECT_API_URL`: Enables remote or localized orchestration metrics tracking.
    - `FLOW_SCHEDULE_MINUTES`: Limits the pipeline execution cadence enforcing HTTP rate bounds natively.
2. If spinning up using Docker Compose, uncomment the respective `prefect-server`, `prefect-worker`, and `web-analytics-flow` containers locally!

### Agent Driven Development Log
I leaned heavily into Spec-Driven Development using an AI coding assistant (Gemini 3.1) to natively blueprint the Python Prefect flow structure via creating rigorous Product Requirement specs initially. You can view the complete iteration reflections natively generated during this session right below:

👉 **[View My Agent AI Reflection Log](prefect/agent_log.md)**
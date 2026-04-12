# Agent Interaction Log: Web Analytics Flow

> Document your experience building this feature with an AI agent. This log is a learning artifact, not a test. Be honest about what worked and what didn't.

---

## 1. Setup

**Agent tool used:** Antigravity (Gemini 3.1 Pro)

**Why this tool?** Used an integrated IDE assistant to act autonomously with access to my workspace files.

**Date:** April 2026

**Total time spent:** ~45 minutes

---

## 2. Initial Specification

_What did you give the agent to start with? Paste or summarize your initial prompt/instruction._

```
Shared the Milestone 2 instruction overview and the web analytics REST API specs (data schema, incremental load parameters, error codes, and Snowflake target table requirements). I asked the agent to initially write the spec into a Product Requirements Document (PRD) before taking any action.
```

**Did you share the PRD with the agent?** Yes, the agent inherently used it during the implementation phase.

---

## 3. Iteration Log

_Document the key back-and-forth iterations. You don't need to capture every message, but capture the important turning points._

### Iteration 1: PRD Creation
- **What I asked:** Read assignment overview and write PRD. Shared API Agent Reference for specific details.
- **What the agent produced:** A detailed PRD matching Snowflake load schema with CSV + COPY INTO.
- **What worked:** Fast integration of API rules (like skipping header and renaming timestamp) and formatting it professionally.
- **What didn't work:** N/A
- **What I changed:** Nothing needed.

### Iteration 2: Writing the Prefect Code
- **What I asked:** Build `prefect/flows/web_analytics_flow.py` according to the PRD spec.
- **What the agent produced:** Fully scripted Python module orchestrating Prefect tasks with `requests`, `pandas`, and `snowflake-connector-python`. Included stages for extracting, deduplicating, exporting to CSV, PUTting to internal stage, and COPY INTO.
- **What worked:** The logic flow and handling of secrets via `.env`.
- **What didn't work:** During the first execution run, a Snowflake SQL `100080` (22000) error threw due to a column mapping mismatch logic implicitly relying on DataFrame structures matching physical snowflake default columns perfectly natively.
- **What I changed:** I sent the error back and the agent fixed the DataFrame structure mapping to exactly extract standard columns natively alongside `METADATA$FILENAME`.

---

## 4. Final Result

**Did the agent-generated code work on first run?** No. 

**If no, what broke?** The initial run revealed I hadn't pushed my Database Schema tables via `snowflake_objects.sql`. The subsequent run caused a column mismatch mapping failure because the CSV contained 6 columns but the target table had 8 (it included generated ones like `_file_name`).

**Percentage of final code written by the agent vs. you:**
- Agent wrote: 95%
- I wrote/modified: 5%

**Key files the agent created or modified:**
- `prefect/prd.md`: Authored the PRD spec based on requirements.
- `prefect/flows/web_analytics_flow.py`: Automated Prefect workflow logic.

---

## 5. What I Learned

### What the agent was good at:
- Rapidly establishing scaffolding and architecting pipelines.
- Standardizing extraction mechanisms with standard python libraries like `requests` and orchestrating them via Prefect structure natively.
- Answering architecture questions, like reviewing legacy loading scripts (`processor/etl/load.py`) to confirm column mapping disparities.

### What the agent struggled with:
- Assuming Snowflake's `COPY INTO` syntax would perfectly map standard CSV formats without forcing explicit mappings explicitly right off the bat, leading to a mismatched column parsing edge case initially.

### What I would do differently next time:
- Directly instruct the agent to explicitly declare all column mappings sequentially during `COPY INTO` operations to prevent metadata mapping headaches.

### Time comparison estimate:
- **With agent:** 45 minutes
- **Without agent (estimate):** 2.5 hours
- **Net impact:** Faster. Allowed me to focus on reviewing infrastructure setups and schema logic rather than fighting Prefect decorators, boilerplate `snowflake-connector` mappings, or requests tracking natively.

---

## 6. Reflection

Using an agent forces a critical shift in perspective from writing code mechanics to writing robust architecture contracts. Spec-driven development heavily improves outputs. It was surprising how seamlessly the agent understood the data contract when fed properly, though slightly concerning how easily it bypassed column mapping declarations assuming a naive deployment standard natively. Next time I'll emphasize explicit SQL mapping rules directly.

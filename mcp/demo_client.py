#!/usr/bin/env python3
"""
dbt MCP Server Demo Client

This script connects to the dbt MCP server running locally via uvx
and demonstrates how an AI agent can discover and interact with your
data models programmatically.

Usage:
    uv run python demo_client.py

Requirements:
    uv sync  (from pyproject.toml)

The MCP server must be running locally:
    cd dbt && MCP_TRANSPORT=sse DBT_PROJECT_DIR=. DBT_PROFILES_DIR=. uvx dbt-mcp
"""

import asyncio
import json
import sys
from datetime import datetime

# Step 0: Import MCP client library
from mcp.client.sse import sse_client
from mcp.client.session import ClientSession

# -------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------
MCP_SERVER_URL = "http://localhost:8000/sse"  # Default dbt-mcp SSE endpoint
OUTPUT_LOG = "demo_output.log"


# -------------------------------------------------------------------
# Helper: log to both console and file
# -------------------------------------------------------------------
log_lines = []

def log(message: str):
    """Print to console and capture for log file."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    log_lines.append(line)


def save_log():
    """Write all captured output to the log file."""
    with open(OUTPUT_LOG, "w") as f:
        f.write(f"dbt MCP Demo Output - {datetime.now().isoformat()}\n")
        f.write("=" * 60 + "\n\n")
        for line in log_lines:
            f.write(line + "\n")
    log(f"Output saved to {OUTPUT_LOG}")


# -------------------------------------------------------------------
# Demo Steps
# -------------------------------------------------------------------

async def run_demo():
    """
    Connect to the dbt MCP server and run a series of demonstrations.
    """

    log("=" * 60)
    log("dbt MCP Server Demo")
    log("=" * 60)
    log("")

    # ----- STEP 1: Connect to the MCP server -----
    log("Step 1: Connecting to dbt MCP server...")
    try:
        async with sse_client(MCP_SERVER_URL) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                log("Connected successfully!")

                # ----- STEP 2: List available tools -----
                log("")
                log("Step 2: Listing available tools...")
                tools = await session.list_tools()
                for tool in tools.tools:
                    log(f"  - {tool.name}: {tool.description}")

                # ----- STEP 3: List all dbt models -----
                log("")
                log("Step 3: Discovering dbt models...")
                try:
                    result = await session.call_tool("list", {"resource_type": ["model"]})
                    # Parse assuming result.content is a list of TextContent objects
                    for item in result.content:
                        data = item.text
                        log(f"  Models: {data}")
                except Exception as e:
                    log(f"  Error in Step 3: {e}")

                # ----- STEP 4: Get details on a specific model -----
                log("")
                log("Step 4: Getting details for a specific model...")
                try:
                    result = await session.call_tool("get_node_details_dev", {"node_id": "stg_web_analytics"})
                    for item in result.content:
                        log(f"  Details: {item.text}")
                except Exception as e:
                    log(f"  Error in Step 4: {e}")

                # ----- STEP 5: Compile SQL for a model -----
                log("")
                log("Step 5: Compiling SQL for a model...")
                try:
                    result = await session.call_tool("compile", {"models": "int_web_analytics_with_customers"})
                    for item in result.content:
                        log(f"  Compiled SQL: {item.text}")
                except Exception as e:
                    log(f"  Error in Step 5: {e}")

                # ----- STEP 6: Explore model lineage -----
                log("")
                log("Step 6: Exploring model lineage...")
                try:
                    result = await session.call_tool("get_lineage_dev", {
                        "unique_id": "model.adventure.stg_web_analytics",
                        "depth": 2
                    })
                    for item in result.content:
                        log(f"  Lineage: {item.text}")
                except Exception as e:
                    log(f"  Error in Step 6: {e}")

                # ----- WRAP UP -----
                log("")
                log("=" * 60)
                log("Demo complete!")
                log("=" * 60)
    except Exception as e:
        log(f"Failed to execute demo: {e}")


# -------------------------------------------------------------------
# Main
# -------------------------------------------------------------------

if __name__ == "__main__":
    try:
        asyncio.run(run_demo())
    except KeyboardInterrupt:
        log("\nDemo interrupted by user.")
    except Exception as e:
        log(f"\nError: {e}")
        log("Make sure the dbt MCP server is running locally.")
        log("Start it with: cd dbt && MCP_TRANSPORT=sse DBT_PROJECT_DIR=. DBT_PROFILES_DIR=. uvx dbt-mcp")
        sys.exit(1)
    finally:
        save_log()

# open-webui-custom-agent

OpenAI-compatible API server for Strands agents with human-in-the-loop support. Designed to plug into Open WebUI as a custom model backend.

## Agents

- **handoff-demo** — General assistant that delegates to the user for clarification via `handoff_to_user`.
- **analytic-agent** — Analytics assistant with dbt metrics, calculator, email, and task planning skills.

## Quick Start

```bash
# 1. Activate virtualenv and load env vars
source ../.venvs/py312_default/bin/activate
source ../.env

# 2. Start the API server (port 8000)
./run_api.sh

# 3. (Optional) Start MLflow UI (port 5001)
./run_mlflow.sh

# 4. (Optional) Start Open WebUI (port 3000)
./run_openwebui.sh
```

## API

- `GET  /v1/models` — List available agents.
- `POST /v1/chat/completions` — Chat with an agent (streaming and non-streaming).

Supports `finish_reason: "handoff"` when the agent needs user input mid-conversation.

## Project Structure

```
agent_api.py          — FastAPI app, agent registry, OpenAI-compatible routes
exceptions.py         — HandoffRequired exception
agents/               — Agent definitions
  handoff_demo_agent.py
  analytic_agent.py
  chat.py             — Shared interactive chat loop
tools/                — Strands @tool functions
  handoff_tools.py
  email_tools.py
  dbt_tools.py
  analytics_tools.py
skills/               — Strands AgentSkills (progressive disclosure)
  task-planning/
```

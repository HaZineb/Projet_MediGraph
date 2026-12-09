# MediGraph

MediGraph is an academic simulation of a clinical workflow. A React interface and FastAPI backend guide a simulated consultation through intake, a summary, human review, and a final report. I designed and built the project individually in **June 2026** at the **École Marocaine des Sciences de l’Ingénieur (EMSI)**.

> This academic prototype does not replace a medical consultation. Use fictional information for demonstrations.

## Workflow and architecture

```mermaid
flowchart LR
    UI["React interface"] --> API["FastAPI"]
    API --> S["LangGraph supervisor"]
    S --> D["Diagnostic agent<br/>Five intake questions and interim care"]
    D --> H["Human review<br/>Workflow pauses"]
    H --> R["Report agent<br/>Final report after review"]
    D -.-> O["Local Ollama model"]
    R -.-> O
    R -.-> M["Local red-flag and notice helpers"]
```

The backend shares consultation state across the graph nodes. The diagnostic agent asks five questions and records an interim recommendation. The consultation pauses for a reviewer to submit a decision before report generation. The report includes the intake summary, the interim recommendation, the review, the red-flag information, and the academic notice. LangChain connects the summary and report steps to Ollama. The backend uses deterministic fallback text when model inference is unavailable. A companion MCP server exposes the same notice and red-flag tools for standalone inspection.

| Directory | Role |
| --- | --- |
| [backend/](backend/) | FastAPI routes, LangGraph workflow, typed consultation state, and agent nodes |
| [frontend/](frontend/) | React interface and consultation API client |
| [mcp_server/](mcp_server/) | MCP server that exposes the academic notice and clinical red-flag tools over standard input and output |

## Run locally

Use Python 3.11, [uv](https://docs.astral.sh/uv/), Node.js with npm, and Ollama for local model inference. From the repository root, install the backend dependencies and pull the default model with Ollama running.

```bash
uv sync
ollama pull llama3.2
uv run uvicorn backend.app.api:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal, start the frontend:

```bash
cd frontend
npm ci
npm run dev -- --port 5173
```

Open `http://127.0.0.1:5173` to walk through a simulated consultation. The API documentation is available at `http://127.0.0.1:8000/docs`. Set `OLLAMA_MODEL` if using a different local model. LangSmith tracing is optional. If enabled locally, keep its key in the ignored `.env` file and use fictional inputs.

### Developer tools

- **MCP Inspector** — Run `npx -y @modelcontextprotocol/inspector uv run python mcp_server/server.py` from the repository root, then connect and list `academic_safety_notice` and `clinical_red_flags`. The MCP process uses standard input and output and waits for a client.
- **LangGraph Studio** — From `backend/`, run `uv run langgraph dev --config langgraph.json`.
- **Windows scripts** — The repository includes launchers for the backend, frontend, MCP Inspector, and LangGraph Studio.

## Implementation scope

The consultation store is in memory. Sessions are cleared when the backend restarts. The project demonstrates orchestration, local inference, and human review in a simulated setting.

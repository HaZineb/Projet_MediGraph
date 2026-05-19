# MediGraph — système d'orientation clinique académique

MediGraph est une application académique multi-agents simulant un workflow clinique encadré par un médecin. Elle ne fournit jamais de diagnostic définitif.

Mention obligatoire affichée par le backend et le frontend:

> Ce système ne remplace pas une consultation médicale.

## Architecture

```text
backend/
  app/
    graph.py
    state.py
    api.py
    nodes/
      supervisor.py
      diagnostic_agent.py
      physician_review.py
      report_agent.py
    tools/
      patient_tools.py
      care_tools.py
      mcp_client.py
    services/
      session_store.py
  requirements.txt
  langgraph.json
frontend/
  src/
    components/
    lib/
mcp_server/
  server.py
README.md
```

## Workflow implémenté

```text
START
→ Supervisor
→ DiagnosticAgent
→ ask_patient (5 questions)
→ recommend_interim_care
→ Supervisor
→ PhysicianReview
→ Supervisor
→ ReportAgent
→ END
```

Le `MedicalState` partagé contient les champs demandés: `messages`, `next`, `question_count`, `interim_care`, `diagnostic_summary`, `physician_treatment`, `final_report`.

## Installation

Backend:

```bash
uv sync
```

Variables d'environnement:

```bash
copy .env.example .env
```

Puis renseigner `LANGSMITH_API_KEY` dans `.env` si tu veux visualiser les traces dans LangSmith.

Ollama avec Llama 3.2:

```bash
ollama pull llama3.2
ollama list
```

Le backend utilise `llama3.2` par défaut via `langchain-ollama`. Pour changer de modèle:

```bash
set OLLAMA_MODEL=llama3.2
```

Frontend:

```bash
cd frontend
npm install
```

## Exécution

API FastAPI:

```bash
uv run uvicorn backend.app.api:app --reload --host 127.0.0.1 --port 8000
```

Ou sur Windows:

```bash
start_backend.cmd
```

Frontend React:

```bash
cd frontend
npm run dev
```

Ou sur Windows depuis la racine:

```bash
start_frontend.cmd
```

Serveur MCP:

```bash
uv run python mcp_server\server.py
```

Important: ce serveur MCP utilise le transport `stdio`. Lance seul dans un terminal, il peut sembler ne rien afficher, car il attend qu'un client MCP communique avec lui. Pour voir une interface et lister les tools, utilise MCP Inspector.

MCP Inspector:

```bash
npx.cmd -y @modelcontextprotocol/inspector uv run python mcp_server/server.py
```

Ou sur Windows:

```bash
start_mcp_inspector.cmd
```

Dans l'interface Inspector:

1. Cliquer sur `Connect`.
2. Ouvrir l'onglet `Tools`.
3. Cliquer sur `List Tools`.
4. Tester `academic_safety_notice` et `clinical_red_flags`.

LangGraph Studio depuis `backend/`:

```bash
cd backend
uv run langgraph dev --config langgraph.json
```

Ou depuis la racine sur Windows:

```bash
start_langgraph_studio.cmd
```

LangSmith:

```env
LANGSMITH_API_KEY=lsv2_pt_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx


Quand ces variables sont présentes dans `.env`, les appels LangChain/Ollama et les exécutions LangGraph peuvent être tracés dans LangSmith.

## Endpoints

- `POST /sessions/start`
- `POST /consultation/start`
- `POST /consultation/resume`
- `GET /consultation/{thread_id}`
- `GET /consultation/{thread_id}/report`

## Notes d'implémentation

- Le Diagnostic Agent pose exactement cinq questions via `ask_patient()`.
- La revue médecin est une interruption Human-in-the-Loop obligatoire avant le rapport final.
- Le rapport final inclut la synthèse, la recommandation intermédiaire, la validation médecin, les signaux d'alerte MCP et la mention académique obligatoire.
- La synthèse et le rapport utilisent Ollama `llama3.2` via LangChain. Si Ollama n'est pas disponible, le backend conserve un fallback déterministe pour ne pas bloquer la démonstration.

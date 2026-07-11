# HCP CRM — AI-first "Log Interaction" module

An AI-first CRM screen for logging interactions with Healthcare Professionals (HCPs).
It offers **two interfaces for the same job**: a **structured form** and a
**conversational chat** powered by a LangGraph agent.

## Tech stack (as required)

| Layer      | Tech |
|------------|------|
| Frontend   | React 18 + Redux Toolkit (Vite) |
| Backend    | Python FastAPI |
| AI         | **LangGraph** ReAct agent |
| LLM        | **Groq `gemma2-9b-it`** (via `langchain-groq`) |
| Database   | MySQL / PostgreSQL (SQLAlchemy) — falls back to SQLite for zero-setup dev |
| Font       | Google **Inter** |

## The 5 LangGraph tools

| Tool | Purpose |
|------|---------|
| `log_interaction` *(mandatory)* | Captures interaction data; uses the LLM to **summarize + extract entities/sentiment/products** from raw notes, then saves it. |
| `edit_interaction` *(mandatory)* | Modifies any field of a logged interaction. |
| `get_interaction` | Fetch one interaction by id. |
| `list_interactions` | List or search interactions (by HCP, topic, product). |
| `delete_interaction` | Remove an interaction. |

The agent (`app/graph/agent.py`) is a LangGraph `create_react_agent` bound to the
Groq LLM and these tools. The `/chat` endpoint runs one agent turn; the structured
form uses plain REST (`/interactions`) but still calls the LLM to enrich notes.

## Architecture

```
Frontend (React+Redux)
  ├─ Structured Form  ──► POST /interactions ─┐
  └─ Chat Panel       ──► POST /chat ─► LangGraph agent ─► [5 tools] ─┐
                                                                       ▼
                                              FastAPI + SQLAlchemy ─► MySQL/PostgreSQL
                                                        │
                                              Groq gemma2-9b-it (summarize/extract)
```

## Setup — one command

```bash
cd frontend
npm install
npm run dev
```

That's it. `npm run dev` boots **both** servers together:
- On first run it auto-creates the Python venv, installs backend deps, and copies
  `backend/.env` from the example (see `frontend/scripts/dev.mjs`).
- Backend (FastAPI) on http://127.0.0.1:8000
- Frontend (Vite) on **http://localhost:5173** ← open this

The app runs **out of the box on SQLite** — no DB setup needed.

### Optional config (`backend/.env`)
- `GROQ_API_KEY` — free key at https://console.groq.com/keys. Needed for the AI
  (summary/entity extraction + chat). Without it, the REST/form save still works;
  AI enrichment is skipped.
- `DATABASE_URL` — to use **MySQL** (XAMPP): create a DB `hcp_crm` in phpMyAdmin and
  uncomment the MySQL line. Tables auto-create. If a MySQL/Postgres URL is set but
  the server is down, the app auto-falls back to SQLite so it never crashes.

API docs: http://127.0.0.1:8000/docs

## Usage

- **Form mode:** fill HCP name + notes → AI auto-fills summary, sentiment, topics.
- **Chat mode:** e.g. *"Log a meeting with Dr. Rao, discussed CardioX, he liked the
  trial data"* → the agent calls `log_interaction`. *"Edit interaction 2, set
  follow-up to send brochure"* → it calls `edit_interaction`.
- The right-hand list shows all logged interactions with inline edit/delete/search.

## API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/interactions` | Create (form) — enriches notes via LLM |
| GET | `/interactions?q=` | List / search |
| GET | `/interactions/{id}` | Get one |
| PUT | `/interactions/{id}` | Update |
| DELETE | `/interactions/{id}` | Delete |
| POST | `/chat` | Conversational LangGraph agent |

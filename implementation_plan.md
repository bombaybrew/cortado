# Cortado — V1 Implementation Plan

> **Reference**: See `features.md` for goals, principles, and scope.  
> This file covers **how** to build V1 — structure, modules, APIs, and phase milestones.

---

## Progress Snapshot

### Foundation
- [x] Project structure and FastAPI app skeleton
- [x] SQLite database with SQLModel (engine, session, lifespan init)
- [x] `models.py` — Task, AgentConfig, Log, Workspace, Setting, TaskMessage

### LLM Layer
- [x] `llm.py` — Provider-based architecture (LLMProvider interface)
- [x] `TogetherProvider` — generate(), list_models(), cost calculation
- [x] `agents.py` — run_agent(), run_architect(), run_developer()
- [x] `logger.py` — log_interaction() persists every agent run
- [x] `prompts/architect.txt` and `prompts/developer.txt`

### API Routes
- [x] `routes/tasks.py` — workspace-scoped task CRUD + Message persistence
- [x] `routes/agent.py` — AgentConfig upsert, /agent/run
- [x] `routes/logs.py` — interaction history + cost aggregation
- [x] `routes/settings.py` — API key save and verify
- [x] `routes/workspaces.py` — workspace CRUD + disk introspection
- [x] `routes/fs.py` — server-side filesystem explorer (/ls, /home)
- [x] `routes/llm.py` — live model discovery (/models, /providers)

### Workspace-Centric Architecture
- [x] Workspace model — name, local path
- [x] Task → Workspace foreign key
- [x] Workspace selector in sidebar (global context)
- [x] Tasks/Logs/Cost scoped to active workspace
- [x] Path validation on workspace registration

### UI
- [x] Single-page app — sidebar + tab layout
- [x] Workspaces tab — register project, server-side folder picker
- [x] Agents tab — rich config cards (model, temp, tokens, prompt preview)
- [x] Agent Config Editor — full-screen modal, temperature slider, token-budget slider (multiples of 1024), live model dropdown from Together.ai
- [x] Logs tab — expandable interaction rows with cost per run
- [x] Cost tab — aggregate stats + per-agent breakdown
- [x] Settings tab — API key input with verify & save

### Quality & Repo
- [x] `.gitignore` — excludes .venv, cortado.db, .env, .DS_Store
- [x] `README.md` — ultra-minimal setup instructions
- [x] No hardcoded API keys in any source file (verified)

---

### Next — Task Execution Flow
- [x] `+ New Task` modal — title + description form, linked to active workspace
- [x] Conversational Task View — print project stats on start, chat-based interaction
- [ ] Run Architect button — fires /agent/run, shows plan output for review
- [ ] Run Developer button — human-gated, only after Architect output approved
- [ ] Task status transitions — pending → in_review → done

### Next — Agent Context (Workspace Awareness)
- [ ] Pass workspace path to agents at run time
- [ ] Architect prompt includes project file tree snapshot
- [ ] Developer prompt includes relevant file contents
- [ ] Skip ignored paths (.git, node_modules, .venv)

### Next — Cost & Logs Polish
- [ ] Per-task cost rollup in task cards
- [ ] Filter logs by workspace
- [ ] Export logs as CSV

### Future (Post V1)
- [ ] Autonomous agent chaining (no human gate)
- [ ] Multi-workspace cost comparison
- [ ] Git integration — auto-commit developer output
- [ ] RAG / file context injection into prompts
- [ ] Memory across tasks (conversation state)
- [ ] Multiple LLM providers (OpenAI, Anthropic)

---

## Stack

| Layer | Choice | Reason |
|---|---|---|
| Backend | FastAPI (Python) | Async, minimal, fits thin-abstraction principle |
| LLM Provider | Together.ai | Per-agent config, easy token/cost tracking |
| Storage | SQLite via SQLModel | Zero-config, portable, sufficient for V1 |
| Frontend | Vanilla HTML + JS | No build step; fast to iterate |

---

## Project Structure

```
cortado/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── models.py            # Task, AgentConfig, Log, Workspace, Setting
│   ├── llm.py               # LLMProvider interface + TogetherProvider
│   ├── agents.py            # run_agent(), run_architect(), run_developer()
│   ├── logger.py            # log_interaction()
│   ├── database.py          # DB engine + session
│   ├── seed_db.py           # Seeds default AgentConfig rows
│   ├── routes/
│   │   ├── tasks.py         # Task CRUD, workspace-scoped
│   │   ├── agent.py         # AgentConfig upsert + /agent/run
│   │   ├── logs.py          # Interaction history + cost aggregation
│   │   ├── settings.py      # API key management
│   │   ├── workspaces.py    # Workspace registration + disk stats
│   │   ├── fs.py            # Server-side folder explorer
│   │   └── llm.py           # Live model discovery
│   ├── prompts/
│   │   ├── architect.txt
│   │   └── developer.txt
│   └── static/
│       ├── index.html       # Single-page UI
│       └── base.css         # Design system
├── .gitignore
├── README.md
└── implementation_plan.md   # This file
```

---

## Key Decisions

| Decision | Choice |
|---|---|
| Storage | SQLite — no Mongo/Redis for V1 |
| Developer output | Strict — code only, no fences |
| Agent chaining | Manual — human approves Architect before Developer runs |
| Default model | mistralai/Mixtral-8x7B-Instruct-v0.1 (Together.ai) |
| Authentication | None for V1 |
| LLM response mode | Synchronous (no streaming) |
| Workspace scope | No workspace = no tasks or agent runs |
| API key storage | SQLite only, never in source code |

---

## Out of Scope (V1)

Refer to `features.md` for full list. Summary:
- Autonomous agent chaining
- Multi-agent orchestration beyond Architect/Developer
- RAG / file context injection
- Memory across tasks
- Git auto-commit

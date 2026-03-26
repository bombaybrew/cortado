# Agent-Augmented Dev Environment (V1)

## 1. Goal

-   Interact with multiple LLM agents
-   Guide dev via architect + developer roles
-   Log all interactions (input/output/tokens/cost)
-   Stay decoupled from Antigravity

## 2. Core Principles

-   Human-in-loop
-   Thin LLM abstraction
-   Observability \> intelligence
-   Simple + composable

## 3. System Overview

User → FastAPI Backend → Agents / LLM / Logger

## 4. Agents

### Architect

-   Break down requirements
-   Suggest approach
-   No unnecessary code

### Developer

-   Implement focused tasks
-   Output code only

## 5. Agent Config

-   name
-   model (Together.ai)
-   temperature
-   system_prompt
-   max_tokens

## 6. Flow

1.  Create task
2.  Send to Architect
3.  Review
4.  Send to Developer
5.  Iterate

## 7. LLM Layer

generate() → text, tokens_in, tokens_out, cost

## 8. Logging

-   agent
-   input/output
-   tokens
-   cost
-   timestamp
-   task_id

## 9. UI

-   Task View
-   Agent Config
-   Logs
-   Cost

## 10. Task Model

-   id
-   title
-   description
-   status
-   created_at

## 11. Backend Modules

-   main.py
-   agents.py
-   llm.py
-   logger.py
-   models.py
-   routes/

## 12. APIs

-   POST /task
-   GET /task/{id}
-   POST /agent/run
-   GET /logs
-   POST /agent

## 13. Prompts

Architect: structured breakdown\
Developer: code only

## 14. Cost Tracking

-   per task
-   per agent
-   per model

## 15. Out of Scope

-   autonomy
-   multi-agent chaining
-   RAG
-   Antigravity integration

## 16. V2

-   orchestrator
-   memory
-   git awareness

## 17. Risks

-   overengineering
-   bad prompts
-   high cost
-   noisy logs

## 18. Success

-   run agents via UI
-   full visibility
-   compare models
-   reuse prompts

## 19. Key Decision

Strict vs loose developer output

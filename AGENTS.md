# Project: Gyanam OS
## Role: Hyper-Personalized Life-Operations Agent (Agentic Middleware)

### 1. Vision
An autonomous "Background Execution Engine" that reduces digital administrative friction (email, calendar, research, finance) for a general audience. It acts as a "Do-er," not just a chatbot.

### 2. Core Tech Stack
- **Orchestration:** LangGraph (Stateful, multi-step reasoning).
- **Infrastructure:** Railway.app (Monorepo hosting Python & n8n).
- **Automation/Limbs:** n8n (Used as the API connector layer for Gmail, Calendar, etc.).
- **Vector Memory:** Pinecone (Long-term semantic memory).
- **State Persistence:** PostgreSQL (Checkpointer for LangGraph).
- **Frontend (MVP):** Open WebUI (serving as the Beta Control Center).
- **Intelligence:** Gemini 1.5 Pro (Primary Reasoning) & GPT-4o mini (Sub-tasks).

### 3. System Architecture
- **LangGraph Node:** Supervisor node for task planning.
- **n8n Integration:** LangGraph triggers n8n webhooks for external actions.
- **Memory Node:** Upserts user preferences and historical data into Pinecone.
- **Persistence:** LangGraph state stored in Postgres on Railway.

### 4. Current Objective (Sprint 1)
Build a "Hello World" agentic workflow:
- The agent reads the user's Google Calendar (via n8n).
- It analyzes the schedule and cross-references it with user preferences.
- It generates a "Perfect Tomorrow" schedule card and presents it in Open WebUI.

### 5. Deployment Domain
gyanam.store (mapped to Railway services).
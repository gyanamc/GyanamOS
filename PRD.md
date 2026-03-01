Technical PRD: Gyanam OS (Agentic Life-Ops)
Status: Draft | Version: 1.0

Stack: LangGraph (Brain) + n8n (Plumbing) + Pinecone (Memory) + Open WebUI (Interface)

Deployment: Railway.app

1. Executive Summary
Gyanam OS is a multi-agent system designed to deprecate traditional "admin work" through autonomous life-operations. It uses a Decoupled Agent Architecture:

Reasoning Engine: LangGraph (Python/FastAPI) handles state, planning, and logic.

Action Layer: n8n Workflows handle API auth, rate-limiting, and 400+ tool integrations.

Frontend: Open WebUI provides a unified "Chat-with-OS" experience via custom "Pipes."

2. System Architecture
The agent must implement the following four-tier architecture:

A. The Brain (LangGraph / Railway)
Node Type: StateGraph

State Schema:

Python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    next_action: str  # The n8n webhook ID to trigger
    user_context: dict # Pulled from Pinecone (preferences, past decisions)
    task_status: str  # 'in_progress', 'awaiting_human', 'completed'
Logic: A "Router" node that determines if a request is a Search (Pinecone), an Action (n8n), or a Query (LLM).

B. The Plumbing (n8n / Railway)
Entry Points: Webhook nodes (POST) accepting JSON from LangGraph.

Toolbox: - Gmail Node: Triage emails, draft replies.

Calendar Node: Check availability, resolve conflicts.

HTTP Request: Custom API calls for bill tracking or niche services.

Feedback Loop: n8n must return a "Result Payload" back to the LangGraph node to update the conversation state.

C. The Memory (Pinecone)
Namespace "Preferences": Store user-specific rules (e.g., "Never schedule meetings before 11 AM").

Namespace "Transactions": RAG for bills, invoices, and past email summaries.

D. The Interface (Open WebUI)
Integration: A custom "Pipe" function in Open WebUI that routes user messages to the LangGraph FastAPI endpoint on Railway.

3. Core Functional Requirements (Sprints)
Sprint 1: The "Life-Ops" Triage (Email & Calendar)
Goal: Agent summarizes the morning's emails and suggests a "Action Card" for conflicts.

Technical Requirement: LangGraph triggers an n8n workflow that fetches the last 20 emails, summarizes them via GPT-4o, and checks the user's Google Calendar for availability.

Sprint 2: Autonomous Bill Management
Goal: Agent identifies "Invoice" emails, extracts data, and tracks them in a Google Sheet.

Technical Requirement: Use n8n's "AI Agent" node to parse PDF attachments from Gmail and "Append Row" to a Google Sheet database.

Sprint 3: The "Memory Cache" (Pinecone Integration)
Goal: "Remember" that I prefer Zoom over Google Meet.

Technical Requirement: Implement a "Upsert to Pinecone" tool in LangGraph that stores successful resolutions as future preferences.

4. Agent Configuration Manifest (AGENTS.md)
The Antigravity Agent must follow these rules at all times.

Markdown
# AGENTS.md - Gyanam OS Project Context

## System Rules
1. **Tool-First Approach:** Always check if an n8n webhook exists for a task before writing custom Python logic.
2. **State Sovereignty:** All conversation states must be persisted in LangGraph Checkpointers (Postgres) on Railway.
3. **No Blind Execution:** Any action involving financial transactions or sending external emails requires a `human_in_the_loop` state interrupt.

## Current Progress
- [ ] Setup FastAPI + LangGraph Boilerplate on Railway
- [ ] Configure n8n Webhook Tunnel
- [ ] Implement Open WebUI "Pipe" for Gyanam OS
- [ ] Connect Pinecone Vector Store

## Active Task
Waiting for user to confirm Railway environment variables.
5. Implementation Steps for the Agent
Initialize Directory Structure:

/brain: FastAPI + LangGraph source.

/plumbing: Exported n8n JSON workflows.

/memory: Pinecone index configuration.

Generate railway.json: Define the service mesh (FastAPI, n8n, Postgres for state).

Draft the "Router" Node: Create the Python logic that differentiates between Gmail_Action and General_Knowledge.

Create the Open WebUI Pipe: Write the Python script for the Open WebUI "Functions" tab to bridge the UI to the Railway URL.
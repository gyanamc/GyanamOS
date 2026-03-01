from typing import Literal
from langgraph.graph import StateGraph, END
from brain.agent.state import AgentState
from memory.vector_store import query_memory, upsert_memory

# Define the graph
builder = StateGraph(AgentState)

# --------------------------------------------------------------------------------
# Node Implementations
# --------------------------------------------------------------------------------

def recall_node(state: AgentState) -> dict:
    """
    Runs at the start of every turn.
    Queries Pinecone for related intents, preferences, and context based on the user's latest message.
    """
    messages = state.get("messages", [])
    if not messages:
        return {}
        
    latest_query = messages[-1].content
    print(f"Recalling memory for query: '{latest_query}'")
    
    # Query all three namespaces
    intents = query_memory(latest_query, "user-intent-registry", top_k=2)
    preferences = query_memory(latest_query, "operational-preferences", top_k=3)
    docs = query_memory(latest_query, "document-context", top_k=2)
    
    return {
        "user_context": {
            "intent_registry": intents,
            "operational_preferences": preferences,
            "document_context": docs
        }
    }

from brain.logic import execute_triage

def router_node(state: AgentState) -> dict:
    """
    Determines if a request is a Search (Pinecone), an Action (n8n), or a Query (LLM).
    """
    messages = state.get("messages", [])
    if not messages:
         return {"task_status": "completed"}
    
    last_message = messages[-1].content.lower()
    
    if "email" in last_message or "calendar" in last_message or "triage" in last_message or "morning" in last_message:
        return {"next_action": "triage_node", "task_status": "in_progress"}
    else:
        return {"next_action": "llm_respond", "task_status": "in_progress"}

def triage_node(state: AgentState) -> dict:
    """
    Executes Sprint 1: Life-Ops Triage
    Fetches data from n8n and uses Gemini 1.5 Pro to synthesize priorities and resolve conflicts.
    """
    return execute_triage(state)

def action_node(state: AgentState) -> dict:
    """
    Executes the next action determined by the router (e.g. calling n8n).
    """
    action = state.get("next_action")
    print(f"Executing action: {action}")
    return {"task_status": "in_progress"}

def responder_node(state: AgentState) -> dict:
    """
    Generates a generic LLM response if no external action is needed.
    """
    print("Generating LLM response...")
    return {"task_status": "in_progress"}

def store_node(state: AgentState) -> dict:
    """
    Runs at the end of every turn.
    Evaluates the interaction and upserts any new learned facts into Pinecone.
    """
    # Placeholder: In a real implementation this would use an LLM to extract facts.
    print("Storing interaction facts to long-term memory...")
    
    return {"task_status": "completed"}

# --------------------------------------------------------------------------------
# Graph Construction
# --------------------------------------------------------------------------------

builder.add_node("recall_node", recall_node)
builder.add_node("triage_node", triage_node)

# Set the Entry Point
builder.set_entry_point("recall_node")

# Simple pipeline: recall context -> execute triage synthesis -> end
builder.add_edge("recall_node", "triage_node")
builder.add_edge("triage_node", END)

# Compile the graph
# Note: Checkpointer will be added here in the future
graph = builder.compile()

from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    The state structure for the Gyanam OS LangGraph agent.
    """
    messages: Annotated[Sequence[BaseMessage], add_messages]
    next_action: str  # The n8n webhook ID to trigger, or 'RESPOND'
    
    # Memory Context injected at the start of a turn
    user_context: TypedDict('UserContext', {
        'intent_registry': list,
        'operational_preferences': list,
        'document_context': list
    })
    
    task_status: str  # 'in_progress', 'awaiting_human', 'completed'

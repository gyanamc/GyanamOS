import os
from dotenv import load_dotenv

# Load env variables for API keys
env_path = os.path.join(os.path.dirname(__file__), 'brain', '.env')
load_dotenv(dotenv_path=env_path)

from brain.agent.graph import graph
from langchain_core.messages import HumanMessage

def test_pipeline():
    print("Initializing test for Sprint 1: Life-Ops Triage...")
    
    # Simulate an incoming message that should trigger the triage router heuristic
    input_message = HumanMessage(content="Hey, can you triage my morning emails and calendar?")
    
    config = {"configurable": {"thread_id": "test_triage_thread"}}
    
    # Invoke Graph
    print("Invoking graph...")
    try:
        final_state = graph.invoke(
            {"messages": [input_message], "user_context": {}},
            config=config
        )
        
        # Output the results
        print("\n=== FINAL GENERATED MESSAGES ===")
        for msg in final_state.get("messages", []):
            if hasattr(msg, 'content'):
                # We care most about the AI's final response
                if msg.__class__.__name__ == "AIMessage":
                    print("\n[AI Response:]")
                    print(msg.content)
            
    except Exception as e:
        print(f"Error during graph execution: {e}")

if __name__ == "__main__":
    test_pipeline()

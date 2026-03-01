import os
from dotenv import load_dotenv

# Load env variables for API keys
env_path = os.path.join(os.path.dirname(__file__), 'brain', '.env')
load_dotenv(dotenv_path=env_path)

from brain.agent.graph import graph
from langchain_core.messages import HumanMessage

def test_sprint_1():
    print("Initializing sprint1_demo.py test...")
    
    # Simulate an incoming message
    input_message = HumanMessage(content="What does my morning look like?")
    
    config = {"configurable": {"thread_id": "sprint1_demo"}}
    
    # Invoke Graph
    print("Invoking LangGraph Triage pipeline...")
    try:
        final_state = graph.invoke(
            {"messages": [input_message], "user_context": {}},
            config=config
        )
        
        # Output the structural results
        print("\n\n=== STRUCTURED BRIEF GENERATED ===")
        for msg in final_state.get("messages", []):
            if hasattr(msg, 'content') and msg.__class__.__name__ == "AIMessage":
                print(msg.content)
            
    except Exception as e:
        print(f"Error during graph execution: {e}")

if __name__ == "__main__":
    test_sprint_1()

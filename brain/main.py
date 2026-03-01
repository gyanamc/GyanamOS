import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage

from brain.agent.graph import graph

app = FastAPI(title="Gyanam OS Brain API", version="1.0")

class ChatRequest(BaseModel):
    message: str
    thread_id: str

class ChatResponse(BaseModel):
    response: dict
    task_status: str

import time
from typing import List, Optional

@app.get("/")
def read_root():
    return {"status": "Gyanam OS Brain is online."}

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    stream: Optional[bool] = False

@app.post("/v1/chat/completions")
async def openai_compatible_chat(request: ChatCompletionRequest):
    """
    OpenAI-Compatible Endpoint for Open WebUI Integration.
    Translates format, calls the graph, and packages back as OpenAI standard response.
    """
    try:
        if not request.messages:
            raise HTTPException(status_code=400, detail="Messages list is empty")
            
        # Extract the latest user message
        latest_message = request.messages[-1].content
        
        # We can use a generic thread ID for this POC, or generate one
        thread_id = "open-webui-session"
        config = {"configurable": {"thread_id": thread_id}}
        
        input_message = HumanMessage(content=latest_message)
        
        # Invoke LangGraph Processing
        state_output = graph.invoke(
            {"messages": [input_message], "user_context": {}},
            config=config
        )
        
        # Extract AI response
        ai_response_text = "No response generated."
        for msg in reversed(state_output.get("messages", [])):
            if msg.__class__.__name__ == "AIMessage":
                ai_response_text = msg.content
                break
                
        # Format as standard OpenAI response JSON
        response_data = {
            "id": "chatcmpl-gyanamos",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": ai_response_text
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            }
        }
        
        return response_data

    except Exception as e:
        print(f"Error in /v1/chat/completions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    The main integration endpoint for Open WebUI pipes.
    Triggers the LangGraph workflow.
    """
    try:
        # Initialize the state config
        config = {"configurable": {"thread_id": request.thread_id}}
        
        # Create the initial message
        input_message = HumanMessage(content=request.message)
        
        # Invoke the graph
        state_output = graph.invoke(
            {"messages": [input_message], "user_context": {}},
            config=config
        )
        
        return ChatResponse(
            response=state_output,
            task_status=state_output.get("task_status", "unknown")
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

"""
Gyanam OS Pipe Integration for Open WebUI
This script registers a custom pipe pointing to the Gyanam OS Brain node.
"""
from typing import List, Union, Generator, Iterator
import httpx
import os

class Pipe:
    def __init__(self):
        # By default point to Railway internal network or localhost
        self.brain_base_url = os.environ.get("OPENAI_API_BASE_URL", "http://brain:8000/v1")
        self.api_key = os.environ.get("OPENAI_API_KEY", "dummy_key")
        
        self.id = "gyanam_os_pipe"
        self.type = "pipe"
        self.name = "Gyanam OS Brain"

    def pipe(self, body: dict) -> Union[str, Generator, Iterator]:
        try:
            # Extract standard fields
            messages = body.get("messages", [])
            model = body.get("model", "gyanam-os-default")
            
            payload = {
                "model": model,
                "messages": messages,
                "stream": False # Fast API configured without streaming for now
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Post to our FastAPI endpoint
            completion_url = f"{self.brain_base_url}/chat/completions"
            
            with httpx.Client(timeout=60.0) as client:
                response = client.post(completion_url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    # Return the content format expected by WebUI
                    if "choices" in data and len(data["choices"]) > 0:
                        return data["choices"][0]["message"]["content"]
                    return "Error: Unexpected response format from Gyanam OS."
                else:
                    return f"Error connecting to Gyanam OS Brain: {response.status_code} - {response.text}"
                    
        except Exception as e:
            return f"Error executing Gyanam OS pipe: {e}"

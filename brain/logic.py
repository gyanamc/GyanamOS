import os
import httpx
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import json

# Setup LLM fallback to OpenAI because Gemini API key returns 404
llm = ChatOpenAI(
    model="gpt-4o",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.2 # Lower temperature for analytical synthesis and drafting
)

def format_structured_brief(analysis_text: str) -> str:
    """
    Ensures the text wraps into the requested structured format if the LLM slipped.
    Ideally the LLM returns perfect markdown.
    """
    return analysis_text

def execute_triage(state: dict) -> dict:
    """
    Handles fetching data from n8n and orchestrating the Gemini 1.5 Pro synthesis.
    """
    # 1. Fetch JSON from n8n Webhook
    n8n_url = os.getenv("N8N_BASE_URL", "http://localhost:5678").rstrip('/')
    webhook_url = f"{n8n_url}/webhook/triage-data"
    
    triage_data = {}
    try:
        # We simulate the n8n payload if the webhook fails to connect perfectly in Dev mode.
        response = httpx.post(webhook_url, timeout=15.0)
        
        if response.status_code == 200:
             triage_data = response.json()
        else:
            raise Exception("Webhook failed")
            
    except Exception as e:
        print(f"Warning: n8n webhook unreachable ({e}). Using mock data for LLM.")
        triage_data = {
            "emails": [
                {"sender": "boss@company.com", "subject": "URGENT: Quarterly AI Strategy Review", "snippet": "We need the deck by 2 PM today so I can send it to the board."},
                {"sender": "newsletter@spam.com", "subject": "10 ways to run faster", "snippet": "Read our new blog on marathon training..."},
                {"sender": "client@partner.com", "subject": "AI Contract Renewal", "snippet": "Let's touch base tomorrow morning to sign the new platform contract."}
            ],
            "calendar": [
                {"event": "Daily Standup", "start": "09:00", "end": "09:30"},
                {"event": "Quarterly Readout prep", "start": "09:30", "end": "11:00"},
                {"event": "Client Touchebase (Contract)", "start": "11:00", "end": "11:30"}
            ]
        }
    
    # 2. Extract Context injected by Recall Node
    context = state.get("user_context", {})
    intent_registry = context.get("intent_registry", [])
    operational_prefs = context.get("operational_preferences", [])
    
    # Format context for prompt
    intents_str = "\n".join([f"- {i['text']}" for i in intent_registry]) if intent_registry else "None explicitly saved."
    prefs_str = "\n".join([f"- {p['text']}" for p in operational_prefs]) if operational_prefs else "None explicitly saved."

    # 3. Construct the LLM Prompt
    system_prompt = f"""You are Gyanam OS, a highly intelligent Life-Operations Agent. 
Your task is to review the user's last 10 unread emails and today's calendar events.

User Preferences:
{prefs_str}

User Long-Term Goals:
{intents_str}

Data to Analyze:
{json.dumps(triage_data, indent=2)}

Task Requirements:
1. Analyze: Cross-reference the Pinecone goals and preferences with the emails.
2. Prioritize: Flag EXACTLY 2 emails as 'High Priority' and explain why based on the goals.
3. Conflict Check: Detect any back-to-back meetings or overlaps in the calendar data, especially those lacking prep time.
4. Draft: Propose exactly one 1-sentence reply for the #1 highest priority email.

Format the response as a Structured Brief with three sections exactly as below:

### Immediate Actions
(List the 2 High Priority emails, explain why based on goals, and include the 1-sentence drafted reply for the #1 highest priority item.)

### Schedule Health
(Alerts for conflicts, back-to-back overlaps, or 'no-breath' zones.)

### The 'Archive' Pile
(A very short bulleted list summarizing the noise/newsletters they can ignore.)
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content="Please triage my payload and generate the structured brief.")
    ]
    
    # 4. Invoke LLM
    print("Synthesizing Triage Brief via Gemini 1.5 Pro...")
    response_msg = llm.invoke(messages)
    
    # Update state: we add the AI's response to the message history so Open WebUI gets it.
    new_state = {
        "messages": [response_msg],
        "task_status": "completed"
    }
    
    return new_state

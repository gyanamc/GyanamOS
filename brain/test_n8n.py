import os
import httpx
from dotenv import load_dotenv

def test_n8n_connection():
    # Load environment variables from brain/.env
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(dotenv_path=env_path)

    n8n_url = os.getenv("N8N_BASE_URL")
    api_key = os.getenv("N8N_API_KEY")

    if not n8n_url or not api_key:
        print("❌ Error: N8N_BASE_URL or N8N_API_KEY is not set in brain/.env")
        return

    # test hitting the n8n API (workflows endpoint) to verify auth
    endpoint = f"{n8n_url.rstrip('/')}/api/v1/users"
    headers = {
        "X-N8N-API-KEY": api_key,
        "Accept": "application/json"
    }

    print(f"Testing connection to n8n at: {endpoint}")
    
    try:
        response = httpx.get(endpoint, headers=headers, timeout=10.0)
        
        if response.status_code == 200:
            print(f"✅ Connection successful! Status: {response.status_code}")
            users = response.json()
            print(f"Found {len(users.get('data', []))} users. Successfully authenticated to n8n API.")
        else:
            print(f"⚠️ Connection failed! Status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except httpx.RequestError as e:
        print(f"❌ Connection error: {str(e)}")

if __name__ == "__main__":
    test_n8n_connection()

import os
from google import genai
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), 'brain', '.env')
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

for model in client.models.list():
    if "gemini" in model.name:
        print(model.name)

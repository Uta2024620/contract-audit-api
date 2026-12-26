import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("API_KEY")    
base_url = os.getenv("BASE_URL")
model_name = os.getenv("MODEL_NAME")
url = f"{base_url}/chat/completions"
headers = {"Authorization":f"Bearer {api_key}","Content-Type":"application/json"}
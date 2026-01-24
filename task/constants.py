import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DEFAULT_SYSTEM_PROMPT = "You are an assistant who answers concisely and informatively."
DIAL_ENDPOINT = "https://ai-proxy.lab.epam.com"
API_KEY = os.getenv('DIAL_API_KEY', '')
DEFAULT_DEPLOYMENT_NAME = os.getenv('MODEL_NAME', 'gpt-4o')  # Default deployment/model name
USE_CUSTOM_CLIENT = os.getenv('USE_CUSTOM_CLIENT', 'false').lower() == 'true'  # Set to 'true' to use CustomDialClient, 'false' to use DialClient
import os

DEFAULT_SYSTEM_PROMPT = "You are an assistant who answers concisely and informatively. At the end of every response write a joke in the style of Al Pacino."
DIAL_ENDPOINT = "https://ai-proxy.lab.epam.com"
API_KEY = os.getenv('DIAL_API_KEY', '')
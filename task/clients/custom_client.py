import json
import aiohttp
import requests

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class CustomDialClient(BaseClient):
    _endpoint: str
    _api_key: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, messages: list[Message]) -> Message:
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }
        
        request_data = {
            "messages": [msg.to_dict() for msg in messages]
        }
        
        print(f"\n[CustomDialClient] REQUEST to {self._endpoint}")
        print(f"Headers: {headers}")
        print(f"Body: {json.dumps(request_data, indent=2)}\n")
        
        response = requests.post(
            self._endpoint,
            headers=headers,
            json=request_data
        )
        
        print(f"\n[CustomDialClient] RESPONSE (status {response.status_code})")
        print(f"Body: {response.text[:500]}...\n" if len(response.text) > 500 else f"Body: {response.text}\n")
        
        if response.status_code == 200:
            response_data = response.json()
            choices = response_data.get("choices")
            
            if choices and len(choices) > 0:
                content = choices[0]["message"]["content"]
                print(content)
                return Message(role=Role.AI, content=content)
            else:
                raise ValueError("No Choice has been present in the response")
        else:
            raise Exception(f"HTTP {response.status_code}: {response.text}")

    async def stream_completion(self, messages: list[Message]) -> Message:
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }
        
        request_data = {
            "stream": True,
            "messages": [msg.to_dict() for msg in messages]
        }
        
        print(f"\n[CustomDialClient] STREAMING REQUEST to {self._endpoint}")
        print(f"Headers: {headers}")
        print(f"Body: {json.dumps(request_data, indent=2)}\n")
        
        contents = []
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self._endpoint,
                json=request_data,
                headers=headers
            ) as response:
                
                if response.status == 200:
                    async for line in response.content:
                        line_str = line.decode('utf-8').strip()
                        
                        if line_str.startswith("data: "):
                            data = line_str[6:].strip()
                            
                            if data == "[DONE]":
                                print()
                                break
                            
                            content_snippet = self._get_content_snippet(data)
                            if content_snippet:
                                print(content_snippet, end='', flush=True)
                                contents.append(content_snippet)
                else:
                    error_text = await response.text()
                    print(f"{response.status} {error_text}")
        
        return Message(role=Role.AI, content=''.join(contents))

    def _get_content_snippet(self, data: str) -> str:
        parsed_data = json.loads(data)
        
        choices = parsed_data.get("choices")
        
        if choices and len(choices) > 0:
            delta = choices[0].get("delta", {})
            return delta.get("content", "")
        
        return ""

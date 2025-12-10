import json
import aiohttp
import requests

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class CustomDialClient(BaseClient):
    _endpoint: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, messages: list[Message]) -> Message:
        # 1. Create headers dict with api-key and Content-Type
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }
        
        # 2. Create request_data dictionary with messages
        request_data = {
            "messages": [msg.to_dict() for msg in messages]
        }
        
        # Print whole request
        print("\n=== REQUEST ===")
        print(f"URL: {self._endpoint}")
        print(f"Headers: {headers}")
        print(f"Body: {json.dumps(request_data, indent=2)}")
        print("===============\n")
        
        # 3. Make POST request
        response = requests.post(
            self._endpoint,
            headers=headers,
            json=request_data
        )
        
        # Print whole response
        print("\n=== RESPONSE ===")
        print(f"Status Code: {response.status_code}")
        print(f"Body: {response.text}")
        print("================\n")
        
        # 5. If status code != 200 then raise Exception
        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        # 4. Get content from response, print it and return message with assistant role and content
        response_json = response.json()
        content = response_json["choices"][0]["message"]["content"]
        print(content)
        return Message(role=Role.ASSISTANT, content=content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        # 1. Create headers dict with api-key and Content-Type
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }
        
        # 2. Create request_data dictionary with stream enabled
        request_data = {
            "stream": True,
            "messages": [msg.to_dict() for msg in messages]
        }
        
        # Print whole request
        print("\n=== STREAM REQUEST ===")
        print(f"URL: {self._endpoint}")
        print(f"Headers: {headers}")
        print(f"Body: {json.dumps(request_data, indent=2)}")
        print("======================\n")
        
        # 3. Create empty list called 'contents' to store content snippets
        contents = []
        
        # 4. Create aiohttp.ClientSession() using 'async with' context manager
        async with aiohttp.ClientSession() as session:
            # 5. Inside session, make POST request
            async with session.post(
                self._endpoint,
                json=request_data,
                headers=headers
            ) as response:
                print("\n=== STREAM RESPONSE ===")
                print(f"Status Code: {response.status}")
                print("Chunks:")
                
                # 6. Get content from chunks
                async for line in response.content:
                    line_str = line.decode('utf-8').strip()
                    
                    # Skip empty lines
                    if not line_str:
                        continue
                    
                    # Check if it's the final chunk
                    if line_str == "data: [DONE]":
                        print("\n[DONE]")
                        break
                    
                    # Process chunks that start with 'data: '
                    if line_str.startswith("data: "):
                        # Remove 'data: ' prefix (6 characters)
                        json_str = line_str[6:]
                        try:
                            chunk_data = json.loads(json_str)
                            # Print the chunk for debugging
                            print(f"Chunk: {json.dumps(chunk_data)}")
                            
                            # Extract content from delta if it exists
                            if "choices" in chunk_data and len(chunk_data["choices"]) > 0:
                                delta = chunk_data["choices"][0].get("delta", {})
                                content_chunk = delta.get("content")
                                if content_chunk:
                                    print(content_chunk, end='', flush=True)
                                    contents.append(content_chunk)
                        except json.JSONDecodeError:
                            # Skip malformed JSON
                            pass
                
                print("\n=======================\n")
        
        # Print empty row (end of streaming)
        print()
        
        # Return Message with assistant role and collected content
        return Message(role=Role.ASSISTANT, content=''.join(contents))


import json
import aiohttp
import requests

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient:
    _endpoint: str
    _api_key: str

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
        
        # 3. Make POST request
        response = requests.post(
            url=self._endpoint,
            headers=headers,
            json=request_data
        )
        
        # 5. Check status code
        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        # 4. Get content from response, print it and return message
        response_json = response.json()
        content = response_json["choices"][0]["message"]["content"]
        print(content)
        return Message(role=Role.AI, content=content)

    def _get_content_snippet(self, line: str) -> str | None:
        """
        Parse a streaming response line and extract content snippet.
        
        Args:
            line: A single line from the streaming response
            
        Returns:
            Content snippet if found, None otherwise
        """
        # Skip empty lines
        if not line:
            return None
        
        # Check if line starts with 'data: '
        if not line.startswith('data: '):
            return None
        
        data_content = line[6:]  # Remove 'data: ' prefix (6 chars)
        
        # Check for [DONE] marker
        if data_content == '[DONE]':
            return None
        
        # Parse JSON chunk
        try:
            chunk_json = json.loads(data_content)
            # Extract content from delta
            if 'choices' in chunk_json and len(chunk_json['choices']) > 0:
                delta = chunk_json['choices'][0].get('delta', {})
                if 'content' in delta:
                    return delta['content']
        except json.JSONDecodeError:
            # Skip invalid JSON
            pass
        
        return None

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
        
        # 3. Create empty list to store content snippets
        contents = []
        
        # 4. Create aiohttp.ClientSession
        async with aiohttp.ClientSession() as session:
            # 5. Make POST request
            async with session.post(
                url=self._endpoint,
                json=request_data,
                headers=headers
            ) as response:
                # 6. Process streaming chunks
                async for line in response.content:
                    line = line.decode('utf-8').strip()
                    
                    # Check for [DONE] marker
                    if line == 'data: [DONE]':
                        break
                    
                    # Get content snippet from line
                    content_snippet = self._get_content_snippet(line)
                    if content_snippet:
                        print(content_snippet, end='', flush=True)
                        contents.append(content_snippet)
        
        # Print newline after streaming
        print()
        
        # Return collected content as assistant message
        full_content = ''.join(contents)
        return Message(role=Role.AI, content=full_content)


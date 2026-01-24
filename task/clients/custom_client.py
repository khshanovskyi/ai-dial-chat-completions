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
            "Api-Key": self._api_key,  # Using Api-Key to match Postman format
            "Content-Type": "application/json"
        }
        
        # 2. Create request_data dictionary with:
        #   - "messages": convert messages list to dict format using msg.to_dict() for each message
        request_data = {
            "stream": False,
            "messages": [msg.to_dict() for msg in messages]
        }
        
        # Print request details (mask API key for security)
        print("\n=== CustomDialClient Request ===")
        print(f"URL: {self._endpoint}")
        headers_masked = {k: ("***MASKED***" if k.lower() in ["api-key", "api_key"] else v) for k, v in headers.items()}
        print(f"Headers: {headers_masked}")
        print(f"Request Body: {json.dumps(request_data, indent=2)}")
        print("=" * 35)
        
        # 3. Make POST request using requests.post() with:
        #   - URL: self._endpoint
        #   - headers: headers from step 1
        #   - json: request_data from step 2
        response = requests.post(
            url=self._endpoint,
            headers=headers,
            json=request_data
        )
        
        # Print response details
        print("\n=== CustomDialClient Response ===")
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Body: {response.text}")
        print("=" * 35)
        
        # 5. If status code != 200 then raise Exception with format: f"HTTP {response.status_code}: {response.text}"
        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
        
        # 4. Get content from response, print it and return message with assistant role and content
        response_json = response.json()
        if "choices" not in response_json or len(response_json["choices"]) == 0:
            raise Exception("No choices in response found")
        
        content = response_json["choices"][0]["message"]["content"]
        print(f"\nAI: {content}\n")
        
        return Message(role=Role.AI, content=content)

    def _get_content_snippet(self, chunk_data: str) -> str | None:
        """
        Parse streaming data chunks and extract content snippet.
        
        Args:
            chunk_data: The chunk data string (without "data: " prefix)
            
        Returns:
            Content snippet string if found, None if chunk is [DONE] or has no content
        """
        # Check if it's the final chunk
        if chunk_data == "[DONE]":
            return None
        
        try:
            chunk_json = json.loads(chunk_data)
            if "choices" in chunk_json and len(chunk_json["choices"]) > 0:
                delta = chunk_json["choices"][0].get("delta", {})
                content_chunk = delta.get("content", "")
                return content_chunk if content_chunk else None
        except json.JSONDecodeError:
            # If JSON parsing fails, return None
            return None
        
        return None

    async def stream_completion(self, messages: list[Message]) -> Message:
        # 1. Create headers dict with api-key and Content-Type
        headers = {
            "Api-Key": self._api_key,  # Using Api-Key to match Postman format
            "Content-Type": "application/json"
        }
        
        # 2. Create request_data dictionary with:
        #    - "stream": True  (enable streaming)
        #    - "messages": convert messages list to dict format using msg.to_dict() for each message
        request_data = {
            "stream": True,
            "messages": [msg.to_dict() for msg in messages]
        }
        
        # Print request details (mask API key for security)
        print("\n=== CustomDialClient Request (Streaming) ===")
        print(f"URL: {self._endpoint}")
        headers_masked = {k: ("***MASKED***" if k.lower() in ["api-key", "api_key"] else v) for k, v in headers.items()}
        print(f"Headers: {headers_masked}")
        print(f"Request Body: {json.dumps(request_data, indent=2)}")
        print("=" * 45)
        
        # 3. Create empty list called 'contents' to store content snippets
        contents = []
        
        # 4. Create aiohttp.ClientSession() using 'async with' context manager
        async with aiohttp.ClientSession() as session:
            # 5. Inside session, make POST request using session.post() with:
            #    - URL: self._endpoint
            #    - json: request_data from step 2
            #    - headers: headers from step 1
            #    - Use 'async with' context manager for response
            async with session.post(
                url=self._endpoint,
                json=request_data,
                headers=headers
            ) as response:
                print(f"\n=== CustomDialClient Response (Streaming) ===")
                print(f"Status Code: {response.status}")
                print(f"Response Headers: {dict(response.headers)}")
                print("Streaming chunks:")
                print("-" * 45)
                
                # 6. Get content from chunks (don't forget that chunk start with `data: `, final chunk is `data: [DONE]`), print
                #    chunks, collect them and return as assistant message
                async for line in response.content:
                    line_str = line.decode('utf-8').strip()
                    
                    if not line_str:
                        continue
                    
                    # Process chunks that start with "data: "
                    if line_str.startswith("data: "):
                        chunk_data = line_str[6:]  # Remove "data: " prefix
                        
                        # Check if it's the final chunk
                        if chunk_data == "[DONE]":
                            print(f"data: [DONE]")
                            break
                        
                        # Print the raw chunk data
                        print(f"data: {chunk_data}")
                        
                        # Use _get_content_snippet to parse the chunk
                        content_chunk = self._get_content_snippet(chunk_data)
                        if content_chunk:
                            print(content_chunk, end="", flush=True)
                            contents.append(content_chunk)
                
                print("\n" + "-" * 45)
                print("=" * 45)
        
        # Print empty row (it will represent the end of streaming and in console we will print input from a new line)
        print()
        
        # Return Message with assistant role and message collected content
        full_content = "".join(contents)
        return Message(role=Role.AI, content=full_content)


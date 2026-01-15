import json
import ssl
import urllib3

import aiohttp
import requests

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class CustomClient(BaseClient):
    _endpoint: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, messages: list[Message]) -> Message:
        #TODO:
        # Take a look at README.md of how the request and regular response are looks like!
        # 1. Create headers dict with api-key and Content-Type
        # 2. Create request_data dictionary with:
        #   - "messages": convert messages list to dict format using msg.to_dict() for each message
        # 3. Make POST request using requests.post() with:
        #   - URL: self._endpoint
        #   - headers: headers from step 1
        #   - json: request_data from step 2
        # 4. Get content from response, print it and return message with assistant role and content
        # 5. If status code != 200 then raise Exception with format: f"HTTP {response.status_code}: {response.text}"
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }
        request_data = {
            "messages": [msg.to_dict() for msg in messages]
        }

        print(f"Request: {json.dumps(request_data, indent=2)}")

        response = requests.post(
            url=self._endpoint,
            headers=headers,
            json=request_data,
            verify=False
        )

        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}: {response.text}")

        response_json = response.json()
        print(f"Response: {json.dumps(response_json, indent=2)}")

        if not response_json.get("choices"):
            raise Exception("No choices in response found")

        content = response_json["choices"][0]["message"]["content"]
        print(content)
        return Message(role=Role.AI, content=content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        #TODO:
        # Take a look at README.md of how the request and streamed response chunks are looks like!
        # 1. Create headers dict with api-key and Content-Type
        # 2. Create request_data dictionary with:
        #    - "stream": True  (enable streaming)
        #    - "messages": convert messages list to dict format using msg.to_dict() for each message
        # 3. Create empty list called 'contents' to store content snippets
        # 4. Create aiohttp.ClientSession() using 'async with' context manager
        # 5. Inside session, make POST request using session.post() with:
        #    - URL: self._endpoint
        #    - json: request_data from step 2
        #    - headers: headers from step 1
        #    - Use 'async with' context manager for response
        # 6. Get content from chunks (don't forget that chunk start with `data: `, final chunk is `data: [DONE]`), print
        #    chunks, collect them and return as assistant message
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }
        request_data = {
            "stream": True,
            "messages": [msg.to_dict() for msg in messages]
        }

        print(f"Request: {json.dumps(request_data, indent=2)}")

        contents = []

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        connector = aiohttp.TCPConnector(ssl=ssl_context)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.post(
                    url=self._endpoint,
                    json=request_data,
                    headers=headers
            ) as response:
                async for line_bytes in response.content:
                    line_str = line_bytes.decode('utf-8').strip()

                    if not line_str:
                        continue

                    if line_str == "data: [DONE]":
                        break

                    if line_str.startswith("data: "):
                        chunk_data = json.loads(line_str[6:])
                        content_chunk = chunk_data.get("choices", [{}])[0].get("delta", {}).get("content")

                        if content_chunk:
                            print(content_chunk, end='', flush=True)
                            contents.append(content_chunk)

        print()
        full_content = ''.join(contents)
        print(f"Full Response Content: {full_content}")
        return Message(role=Role.AI, content=full_content)


import json
import aiohttp
import requests

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):
    _endpoint: str
    _api_key: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, messages: list[Message]) -> Message:
        """
        Send synchronous request to DIAL API and return AI response.
        """
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json",
        }
        request_data = {
            "messages": [msg.to_dict() for msg in messages],
        }

        print("\n--- Custom Client Request ---")
        print(json.dumps(request_data, indent=2))

        response = requests.post(
            self._endpoint,
            headers=headers,
            json=request_data,
            timeout=60,
        )

        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}: {response.text}")

        data = response.json()
        print("--- Custom Client Response ---")
        print(json.dumps(data, indent=2))

        choices = data.get("choices")
        if not choices:
            raise ValueError("No choice has been present in the response")

        content = choices[0].get("message", {}).get("content", "")
        print(content)
        return Message(role=Role.AI, content=content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        """
        Send asynchronous streaming request to DIAL API and return AI response.
        """
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json",
        }
        request_data = {
            "stream": True,
            "messages": [msg.to_dict() for msg in messages],
        }

        print("\n--- Custom Client Stream Request ---")
        print(json.dumps(request_data, indent=2))

        contents: list[str] = []

        async with aiohttp.ClientSession() as session:
            async with session.post(self._endpoint, headers=headers, json=request_data) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"{response.status} {error_text}")

                async for line in response.content:
                    if not line:
                        continue
                    line_str = line.decode("utf-8").strip()
                    if not line_str or not line_str.startswith("data:"):
                        continue

                    data = line_str[5:].strip()
                    if not data:
                        continue

                    if data == "[DONE]":
                        print()
                        break

                    snippet = self._get_content_snippet(data)
                    if snippet:
                        print(snippet, end="")
                        contents.append(snippet)

        if contents:
            print()

        aggregated = "".join(contents)
        print("--- Custom Client Stream Aggregated ---")
        print(aggregated)
        return Message(role=Role.AI, content=aggregated)

    def _get_content_snippet(self, data: str) -> str:
        """
        Extract content from streaming data chunk.
        """
        try:
            payload = json.loads(data)
        except json.JSONDecodeError:
            return ""

        choices = payload.get("choices")
        if not choices:
            return ""

        delta = choices[0].get("delta", {})
        return delta.get("content", "")

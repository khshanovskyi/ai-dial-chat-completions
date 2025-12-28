import json
import aiohttp
import requests
import ssl

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE


class CustomDialClient(BaseClient):
    _endpoint: str
    _api_key: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, messages: list[Message]) -> Message:
        headers = {"api-key": self._api_key, "Content-Type": "application/json"}
        request_data = {"messages": [msg.to_dict() for msg in messages]}

        response = requests.post(url=self._endpoint, headers=headers, json=request_data)

        if response.status_code == 200:
            response = response.json()
            choices = response.get("choices")
            if choices:
                content = choices[0]["message"]["content"]
                print(content)
                return Message(role=Role.AI, content=content)
            else:
                raise ValueError("No choices response contains.")

        raise Exception(f"HTTP {response.status_code}: {response.text}")

    def _get_content_snippet(self, data):
        data = json.loads(data)

        if choices := data.get("choices"):
            delta = choices[0]["delta"]
            return delta.get("content", "")

        return ""

    async def stream_completion(self, messages: list[Message]) -> Message:
        headers = {"api-key": self._api_key, "Content-Type": "application/json"}
        request_data = {"stream": True, "messages": [msg.to_dict() for msg in messages]}

        contents = []

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url=self._endpoint, headers=headers, json=request_data, ssl=ssl_context
            ) as response:

                if response.status == 200:
                    async for line in response.content:
                        line_str = line.decode("utf-8").strip()
                        if line_str.startswith("data: "):
                            data = line_str[6:].strip()
                            if data != "[DONE]":
                                content = self._get_content_snippet(data)
                                print(content, end="")
                                contents.append(content)
                            else:
                                print()
                else:
                    error_text = await response.text()
                    raise Exception(f"Error {error_text}, http status {response.status}")

        return Message(role=Role.AI, content="".join(contents))

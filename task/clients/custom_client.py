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
    _headers: dict

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"
        self._headers = {
            "Content-Type": "application/json",
            "Api-Key": self._api_key,
        }

    def get_completion(self, messages: list[Message]) -> Message:
        request_data = {
            "messages": [message.to_dict() for message in messages],
        }

        response = requests.post(url=self._endpoint, headers=self._headers, json=request_data)

        print(f"Request: {response.request} /n response:{response.json()}")
        if response.status_code == 200:
            data = response.json()
            choices = data.get("choices", [])
            if choice := choices[0]:
                message = choice.get("message", {})
                content = message.get("content")
                print(content)
                return Message(Role.AI, content)
            else:
                raise ValueError("Invalid response from Dial API")
        else:
            raise Exception(f"HTTP {response.status_code}: {response.text}")

    async def stream_completion(self, messages: list[Message]) -> Message:
        request_data = {
            "stream": True,
            "messages": [msg.to_dict() for msg in messages]
        }

        answers = []
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url=self._endpoint, headers=self._headers, json=request_data) as response:
                if response.status == 200:
                    async for line in response.content:
                        data_key = "data: "
                        line = line.decode().strip()
                        if line.startswith(data_key):
                            data = line[len(data_key):].strip()
                            if data == "[DONE]":
                                print()
                            else:
                                answer = self._parse_answer_from(data)
                                print(answer, end='')
                                answers.append(answer)
                else:
                    error_text = await response.text()
                    print(f"{response.status} {error_text}")
                return Message(role=Role.AI, content=''.join(answers))

    def _parse_answer_from(self, data: str) -> str:
        data = json.loads(data)
        if choices := data.get("choices"):
            delta = choices[0].get("delta", {})
            return delta.get("content", "")
        else:
            return ""

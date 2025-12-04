import json
import aiohttp
import requests

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class CustomDialClient(BaseClient):

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = f"{DIAL_ENDPOINT}/openai/deployments/{deployment_name}/chat/completions"
        self._headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json"
        }

    def get_completion(self, messages: list[Message]) -> Message:
        try:
            response = requests.request(
                method="POST",
                url=self._endpoint,
                headers=self.headers,
                json={
                    "messages": [message.to_dict() for message in messages]
                }
            )
            if response.status_code != 200:
                raise Exception(f"API call failed: [{response.status_code}] {response.reason}: {response.content}")

            choices = response.json().get("choices")
            if choices:
                content = choices[0].get("message", {}).get("content")
                print(content)
                return Message(Role.AI, content)
            raise Exception(f"No choice presented")
        except Exception as e:
            raise Exception(f"Error during API request: {e}")

    async def stream_completion(self, messages: list[Message]) -> Message:
        contents = []
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                        url=self._endpoint,
                        headers=self._headers,
                        json={
                            "stream": True,
                            "messages": [message.to_dict() for message in messages]
                        }
                ) as response:
                    if response.status == 200:
                        async for content in response.content: #<StreamReader 3622 bytes>
                            content_str = content.decode('utf-8').strip()
                            if content_str.startswith("data: "):
                                data = content_str[6:].strip()
                                if data != "[DONE]":
                                    try:
                                        content_chunck = json.loads(data)["choices"][0]["delta"].get("content",'')
                                        print(content_chunck, end='')
                                        contents.append(content_chunck)
                                    except Exception as e:
                                        raise Exception(f"Some issue during parsing the response: {data}, {e}")
                                else:
                                    print()
                    else:
                        error_text = await response.text()
                        print(f"{response.status} {error_text}")
                    return Message(role=Role.AI, content=''.join(contents))
        except Exception as e:
            raise Exception(f"Error during streaming: {e}")

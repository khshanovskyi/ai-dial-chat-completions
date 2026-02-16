from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self.client = Dial(
            base_url=DIAL_ENDPOINT,
            api_key=self._api_key
        )
        self.async_client = AsyncDial(
            base_url=DIAL_ENDPOINT,
            api_key=self._api_key
        )

    def get_completion(self, messages: list[Message]) -> Message:
        response = self.client.chat.completions.create(
            deployment_name=self._deployment_name,
            messages=[msg.to_dict() for msg in messages]
        )
        
        if response.choices and len(response.choices) > 0:
            message = response.choices[0].message
            if message:
                content = message.content
                print(content)
                return Message(role=Role.AI, content=content)
        
        raise Exception("No choices in response")

    async def stream_completion(self, messages: list[Message]) -> Message:
        response = await self.async_client.chat.completions.create(
            deployment_name=self._deployment_name,
            messages=[msg.to_dict() for msg in messages],
            stream=True
        )
        
        contents = []
        
        async for chunk in response:
            if chunk.choices and len(chunk.choices) > 0:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    print(delta.content, end='', flush=True)
                    contents.append(delta.content)
        
        return Message(role=Role.AI, content=''.join(contents))

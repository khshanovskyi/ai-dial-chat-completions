from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT, API_KEY
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):

    def __init__(self, deployment_name: str):
        # 1. Create Dial client
        super().__init__(deployment_name)
        self.client = Dial(
            api_key=API_KEY,
            base_url=DIAL_ENDPOINT
        )
        # 2. Create AsyncDial client
        self.async_client = AsyncDial(
            api_key=API_KEY,
            base_url=DIAL_ENDPOINT
        )

    def get_completion(self, messages: list[Message]) -> Message:

        completion = self.client.chat.completions.create(
            deployment_name=self._deployment_name,
            stream=False,
            messages=[msg.to_dict() for msg in messages],
            api_version="2024-02-15-preview",
        )
        if completion.choices and completion.choices[0].message:
            message = completion.choices[0].message
            print('Message: ', message)
            return Message(Role.AI, message)
        
        raise Exception("No choices in response found")

    async def stream_completion(self, messages: list[Message]) -> Message:
        completion = await self.async_client.chat.completions.create(
            deployment_name=self._deployment_name,
            stream=True,
            messages=[msg.to_dict() for msg in messages],
            api_version="2024-02-15-preview",
        )
        contents = []        
        async for chunk in completion:
            if chunk.choices and chunk.choices[0] and chunk.choices[0].delta and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                contents.append(content)

        print()
        return Message(Role.AI, contents)


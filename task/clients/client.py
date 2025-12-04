
from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role

class DialClient(BaseClient):
    dial_client: Dial
    async_dial_client: Dial

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self.dial_client = Dial(
            api_key=self._api_key,
            base_url=DIAL_ENDPOINT
        )
        self.async_dial_client = AsyncDial(
            api_key=self._api_key,
            base_url=DIAL_ENDPOINT
        )


    def get_completion(self, messages: list[Message]) -> Message:
        choices = self.dial_client.chat.completions.create(
            deployment_name=self._deployment_name,
            stream=False,
            messages=[message.to_dict() for message in messages],
        ).choices
        if choices and choices[0].message:
            print(choices[0].message.content)
            return Message(
                role=Role.AI,
                content=choices[0].message.content
            )
        raise Exception("No choices in response found")


    async def stream_completion(self, messages: list[Message]) -> Message:
        chunks = await self.async_dial_client.chat.completions.create(
            deployment_name=self._deployment_name,
            stream=True,
            messages=[message.to_dict() for message in messages],
        )
        contents = []
        async for chunk in chunks:
            if chunk.choices and len(chunk.choices) > 0:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    print(delta.content, end='')
                    contents.append(delta.content)
        print()
        return Message(
            role=Role.AI,
            content="".join(contents)
        )



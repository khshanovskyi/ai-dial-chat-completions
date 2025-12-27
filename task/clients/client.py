from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):
    _client: Dial
    _async_client: AsyncDial

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._client = Dial(
            base_url=DIAL_ENDPOINT,
            api_key=self._api_key,
        )
        self._async_client = AsyncDial(
            base_url=DIAL_ENDPOINT,
            api_key=self._api_key,
        )

    def get_completion(self, messages: list[Message]) -> Message:
        response = self._client.chat.completions.create(
            deployment_name=self._deployment_name,
            stream=False,
            messages=[message.to_dict() for message in messages],
        )

        if choices := response.choices:
            if message := choices[0].message:
                print(message.content)
                return Message(Role.AI, message.content)

        raise Exception("Missing choices from AI response")

    async def stream_completion(self, messages: list[Message]) -> Message:
        responses = await self._async_client.chat.completions.create(
            deployment_name=self._deployment_name,
            stream=True,
            messages=[message.to_dict() for message in messages],
        )

        answers = [""]
        async for chunk in responses:
            if choice := next(iter(chunk.choices), None):
                delta = choice.delta
                if content := delta.content:
                    print(content, end='')
                    answers.append(delta.content)
        print()
        return Message(Role.AI, ''.join(answers))


from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):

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
            messages=[msg.to_dict() for msg in messages],
        )

        choices = getattr(response, "choices", None)
        if choices is None and isinstance(response, dict):
            choices = response.get("choices")

        if not choices:
            raise Exception("No choices in response found")

        first_choice = choices[0]
        message_payload = getattr(first_choice, "message", None)
        if message_payload is None and isinstance(first_choice, dict):
            message_payload = first_choice.get("message")

        if not message_payload:
            raise Exception("No message found in the first choice")

        content = getattr(message_payload, "content", None)
        if content is None and isinstance(message_payload, dict):
            content = message_payload.get("content", "")

        print(content)
        return Message(role=Role.AI, content=content or "")

    async def stream_completion(self, messages: list[Message]) -> Message:
        chunks = await self._async_client.chat.completions.create(
            deployment_name=self._deployment_name,
            messages=[msg.to_dict() for msg in messages],
            stream=True,
        )

        contents: list[str] = []

        async for chunk in chunks:
            choices = getattr(chunk, "choices", None)
            if choices is None and isinstance(chunk, dict):
                choices = chunk.get("choices")

            if not choices:
                continue

            first_choice = choices[0]
            delta = getattr(first_choice, "delta", None)
            if delta is None and isinstance(first_choice, dict):
                delta = first_choice.get("delta")

            if not delta:
                continue

            content = getattr(delta, "content", None)
            if content is None and isinstance(delta, dict):
                content = delta.get("content")

            if content:
                print(content, end="")
                contents.append(content)

        print()
        return Message(role=Role.AI, content="".join(contents))

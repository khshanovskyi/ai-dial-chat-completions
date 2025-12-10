from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        # 1. Create Dial client
        self.client = Dial(base_url=DIAL_ENDPOINT, api_key=self._api_key)
        # 2. Create AsyncDial client
        self.async_client = AsyncDial(base_url=DIAL_ENDPOINT, api_key=self._api_key)

    def get_completion(self, messages: list[Message]) -> Message:
        # 1. Create chat completions with client
        response = self.client.chat.completions.create(
            deployment_name=self._deployment_name,
            messages=[msg.to_dict() for msg in messages]
        )
        
        # 3. If choices are not present then raise Exception
        if not response.choices:
            raise Exception("No choices in response found")
        
        # 2. Get content from response, print it and return message with assistant role and content
        content = response.choices[0].message.content
        print(content)
        return Message(role=Role.ASSISTANT, content=content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        # 1. Create chat completions with async client
        chunks = await self.async_client.chat.completions.create(
            deployment_name=self._deployment_name,
            messages=[msg.to_dict() for msg in messages],
            stream=True
        )
        
        # 2. Create array with `contents` name (here we will collect all content chunks)
        contents = []
        
        # 3. Make async loop from `chunks` (from 1st step)
        async for chunk in chunks:
            if chunk.choices:
                content_chunk = chunk.choices[0].delta.content
                if content_chunk:
                    # 4. Print content chunk and collect it contents array
                    print(content_chunk, end='', flush=True)
                    contents.append(content_chunk)
        
        # 5. Print empty row (it will represent the end of streaming)
        print()
        
        # 6. Return Message with assistant role and message collected content
        return Message(role=Role.ASSISTANT, content=''.join(contents))

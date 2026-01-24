from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        # Documentation: https://pypi.org/project/aidial-client/ (here you can find how to create and use these clients)
        # 1. Create Dial client
        self.client = Dial(
            api_key=self._api_key,
            base_url=DIAL_ENDPOINT
        )
        # 2. Create AsyncDial client
        self.async_client = AsyncDial(
            api_key=self._api_key,
            base_url=DIAL_ENDPOINT
        )

    def get_completion(self, messages: list[Message]) -> Message:
        # 1. Create chat completions with client
        #    Hint: to unpack messages you can use the `to_dict()` method from Message object
        messages_dict = [msg.to_dict() for msg in messages]
        try:
            response = self.client.chat.completions.create(
                deployment_name=self._deployment_name,
                messages=messages_dict
            )
        except Exception as e:
            error_msg = str(e)
            if "403" in error_msg or "Access denied" in error_msg:
                raise Exception(
                    f"Access denied (403). Please check:\n"
                    f"1. You are connected to EPAM VPN\n"
                    f"2. Your API key is valid and has access to deployment '{self._deployment_name}'\n"
                    f"3. Verify available deployments at: https://ai-proxy.lab.epam.com/openai/models\n"
                    f"Original error: {error_msg}"
                )
            raise
        
        # 2. Get content from response, print it and return message with assistant role and content
        # 3. If choices are not present then raise Exception("No choices in response found")
        if not response.choices or len(response.choices) == 0:
            raise Exception("No choices in response found")
        
        content = response.choices[0].message.content
        print(f"\nAI: {content}\n")
        
        return Message(role=Role.AI, content=content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        # 1. Create chat completions with async client
        #    Hint: don't forget to add `stream=True` in call.
        messages_dict = [msg.to_dict() for msg in messages]
        try:
            stream = await self.async_client.chat.completions.create(
                deployment_name=self._deployment_name,
                messages=messages_dict,
                stream=True
            )
        except Exception as e:
            error_msg = str(e)
            if "403" in error_msg or "Access denied" in error_msg:
                raise Exception(
                    f"Access denied (403). Please check:\n"
                    f"1. You are connected to EPAM VPN\n"
                    f"2. Your API key is valid and has access to deployment '{self._deployment_name}'\n"
                    f"3. Verify available deployments at: https://ai-proxy.lab.epam.com/openai/models\n"
                    f"Original error: {error_msg}"
                )
            raise
        
        # 2. Create array with `contents` name (here we will collect all content chunks)
        contents = []
        
        # 3. Make async loop from `chunks` (from 1st step)
        async for chunk in stream:
        # 4. Print content chunk and collect it contents array
            if chunk.choices and len(chunk.choices) > 0:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    content_chunk = delta.content
                    print(content_chunk, end="", flush=True)
                    contents.append(content_chunk)
        
        # 5. Print empty row `print()` (it will represent the end of streaming and in console we will print input from a new line)
        print()
        
        # 6. Return Message with assistant role and message collected content
        full_content = "".join(contents)
        return Message(role=Role.AI, content=full_content)

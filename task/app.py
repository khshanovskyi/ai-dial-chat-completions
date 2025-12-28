import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    client = DialClient(deployment_name="gpt-4o")
    custom_client = CustomDialClient(deployment_name="gpt-4o")
    conversation = Conversation()

    print("Provide System prompt or press 'enter' to continue.")
    prompt = input("> ").strip()

    if prompt:
        conversation.add_message(message=Message(role=Role.SYSTEM, content=prompt))
        print("System prompt is added to history.")
    else:
        conversation.add_message(message=Message(role=Role.SYSTEM, content=DEFAULT_SYSTEM_PROMPT))
        print("No input from the User. Default prompt is used.")

    print()
    print("Type your question or 'exit' to quit.")

    while True:
        user_prompt = str(input("> ").strip())
        if user_prompt.lower() == "exit":
            print("Going to exit chat")
            break

        message = Message(role=Role.USER, content=user_prompt)
        conversation.add_message(message=message)

        if stream:
            message = await custom_client.stream_completion(messages=conversation.get_messages())
        else:
            message = custom_client.get_completion(messages=conversation.get_messages())

        conversation.add_message(message=message)


asyncio.run(start(True))

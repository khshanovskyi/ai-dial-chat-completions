import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role

async def start(stream: bool) -> None:
    client = DialClient(
        deployment_name='gpt-4',
    )

    custom_client = CustomDialClient(
        deployment_name='gpt-4',
    )

    conversation = Conversation()

    prompt = DEFAULT_SYSTEM_PROMPT
    message = Message(Role.SYSTEM, prompt)
    conversation.add_message(message)

    print("Type your question or 'exit' to quit.")
    while True:
        message = input().strip()

        if message.lower() == "exit":
            print("Goodbye!")
            break
        else:
            message = Message(Role.USER, message)
            conversation.add_message(message)

            print("AI answer:")
            if stream:
                ai_response = await custom_client.stream_completion(conversation.get_messages())
            else:
                ai_response = client.get_completion(conversation.get_messages())

            ai_message = Message(Role.AI, ai_response.content)
            conversation.add_message(ai_message)

asyncio.run(
    start(True)
)

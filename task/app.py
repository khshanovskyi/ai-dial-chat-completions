import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import DialClient as CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    deployment_name = input("Enter deployment/model name (default 'gpt-4o'): ").strip() or "gpt-4o"

    sdk_client = DialClient(deployment_name)
    custom_client = CustomDialClient(deployment_name)

    client_choice = input("Select client [sdk/custom] (default sdk): ").strip().lower()
    active_client = custom_client if client_choice == "custom" else sdk_client

    conversation = Conversation()

    system_prompt = input("Provide system prompt or press Enter for default:\n> ").strip()
    system_message = Message(
        role=Role.SYSTEM,
        content=system_prompt or DEFAULT_SYSTEM_PROMPT
    )
    conversation.add_message(system_message)

    print("\nType your message or 'exit' to quit.")

    while True:
        user_input = input("> ").strip()
        if not user_input:
            continue
        if user_input.lower() == "exit":
            print("Exiting the chat. Goodbye!")
            break

        user_message = Message(role=Role.USER, content=user_input)
        conversation.add_message(user_message)

        try:
            if stream:
                ai_message = await active_client.stream_completion(conversation.get_messages())
            else:
                ai_message = active_client.get_completion(conversation.get_messages())
                print(f"AI: {ai_message.content}")
        except Exception as exc:
            print(f"Error: {exc}")
            conversation.messages.pop()
            continue

        conversation.add_message(ai_message)


asyncio.run(
    start(True)
)

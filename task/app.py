import argparse
import asyncio
import sys
from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT, DEPLOMENT_NAME
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role

async def start(stream: bool, custom_client: bool) -> None:

    dial_client = (
        CustomDialClient(deployment_name=DEPLOMENT_NAME)
        if custom_client
        else DialClient(deployment_name=DEPLOMENT_NAME)
    )

    conversation = Conversation()

    mode_info = f"{'(mode is stream)' if stream else ''} {'(custom client)' if custom_client else ''}"

    print(f"Provide a system prompt or press 'Enter' to use the default prompt {mode_info}")
    system_prompt = input("> ").strip()
    if system_prompt:
        conversation.add_message(Message(Role.SYSTEM, system_prompt))
    else:
        conversation.add_message(Message(Role.SYSTEM, DEFAULT_SYSTEM_PROMPT))
        print(f"No system prompt provided. Using default: '{DEFAULT_SYSTEM_PROMPT}'")

    print(f"Type your question or 'exit' to quit. {mode_info}")
    while True:
        user_prompt = input("?> ").strip()
        if user_prompt.lower() == "exit":
            print("Exiting the chat.")
            break

        conversation.add_message(Message(Role.USER, user_prompt))
        print("AI: ", end="")
        if stream:
            ai_response = await dial_client.stream_completion(conversation.get_messages())
        else:
            ai_response = dial_client.get_completion(conversation.get_messages())
        conversation.add_message(ai_response)

def parse_arguments():
    parser = argparse.ArgumentParser(description="Start a chat session with the AI assistant.")
    parser.add_argument(
        "-stream_mode",
        default="false",
        help="Enable stream mode for real-time AI response. Defaults to 'false'.",
    )
    parser.add_argument(
        "-custom_client",
        default="false",
        help="Use the CustomDialClient instead of the standard one. Defaults to 'false'.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()

    stream_mode_bool = args.stream_mode.strip().lower() == "true"
    custom_client_bool = args.custom_client.strip().lower() == "true"

    asyncio.run(start(stream_mode_bool, custom_client_bool))


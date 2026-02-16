import argparse
import asyncio

from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role

async def start(stream: bool, use_custom_client: bool = False) -> None:

    deployment_name = "gpt-4o"
    
    if use_custom_client:
        print("Using CustomDialClient (raw HTTP requests)")
        client = CustomDialClient(deployment_name)
    else:
        from task.clients.client import DialClient
        print("Using DialClient")
        client = DialClient(deployment_name)

    print("Streaming mode is", "enabled" if stream else "disabled")

    conversation = Conversation()
    
    system_prompt_input = input(f"Enter system prompt (or press Enter for default): ").strip()
    system_prompt = system_prompt_input if system_prompt_input else DEFAULT_SYSTEM_PROMPT
    
    system_message = Message(role=Role.SYSTEM, content=system_prompt)
    conversation.add_message(system_message)
    
    print(f"\nSystem prompt set to: {system_prompt}")
    print(f"Mode: {'Streaming' if stream else 'Non-streaming'}")
    print("\nStart conversation Type 'exit' to quit.\n")
    
    while True:
        user_input = input("\nYou: ").strip()
        
        if user_input.lower() == "exit":
            print("Goodbye")
            break
        
        if not user_input:
            continue
        
        user_message = Message(role=Role.USER, content=user_input)
        conversation.add_message(user_message)
        
        print("\nAI: ", end='', flush=True)
        
        if stream:
            response = await client.stream_completion(conversation.get_messages())
        else:
            response = client.get_completion(conversation.get_messages())
        
        conversation.add_message(response)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DIAL Chat Completion Application")
    parser.add_argument(
        "--stream",
        action="store_true",
        default=True,
        help="Enable streaming mode (Default mode)"
    )
    parser.add_argument(
        "--no-stream",
        dest="stream",
        action="store_false",
        help="Disable streaming mode"
    )
    parser.add_argument(
        "--custom",
        dest="use_custom_client",
        action="store_true",
        default=True,
        help="Use CustomDialClient with raw HTTP (Default client)"
    )
    parser.add_argument(
        "--aidial",
        dest="use_custom_client",
        action="store_false",
        help="Use DialClient with aidial-client library"
    )
    
    args = parser.parse_args()
    
    asyncio.run(
        start(stream=args.stream, use_custom_client=args.use_custom_client)
    )

import asyncio

from task.clients.client import DialClient
from task.clients.client import DialClient as CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    # 1.1. Create DialClient
    client = DialClient(deployment_name="gpt-4o")
    
    # 1.2. TODO: Uncomment to use CustomDialClient instead
    # from task.clients.custom_client import DialClient as CustomDialClient
    client = CustomDialClient(deployment_name="gpt-4o")
    
    # 2. Create Conversation object
    conversation = Conversation()
    
    # 3. Get System prompt from console or use default
    print("Enter system prompt (or press Enter to use default):")
    system_prompt_input = input().strip()
    system_prompt = system_prompt_input if system_prompt_input else DEFAULT_SYSTEM_PROMPT
    conversation.add_message(Message(role=Role.SYSTEM, content=system_prompt))
    
    print(f"\nUsing system prompt: {system_prompt}")
    print("Chat started! Type 'exit' to quit.\n")
    
    # 4. Infinite cycle to get user message from console
    while True:
        # Get user input
        print("You: ", end="")
        user_input = input().strip()
        
        # 5. If user message is 'exit' then stop the loop
        if user_input.lower() == "exit":
            print("Goodbye!")
            break
        
        if not user_input:
            continue
        
        # 6. Add user message to conversation history
        conversation.add_message(Message(role=Role.USER, content=user_input))
        
        # 7. Call stream_completion() or get_completion() based on stream param
        print("Assistant: ", end="")
        if stream:
            response = await client.stream_completion(conversation.get_messages())
        else:
            response = client.get_completion(conversation.get_messages())
        
        # 8. Add generated message to history
        conversation.add_message(response)
        print()


asyncio.run(
    start(True)
)

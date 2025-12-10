import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    # 1.1. Create DialClient with deployment_name gpt-4
    # client = DialClient(deployment_name="gpt-4")
    client = CustomDialClient(deployment_name="gpt-4")
    
    # 2. Create Conversation object
    conversation = Conversation()
    
    # 3. Get System prompt from console or use default and add to conversation messages
    system_message = Message(role=Role.SYSTEM, content=DEFAULT_SYSTEM_PROMPT)
    conversation.add_message(system_message)
    
    # 4. Use infinite cycle (while True) and get user message from console
    while True:
        user_input = input("You: ")
        
        # 5. If user message is `exit` then stop the loop
        if user_input.strip().lower() == "exit":
            print("Goodbye!")
            break
        
        # 6. Add user message to conversation history (role 'user')
        user_message = Message(role=Role.USER, content=user_input)
        conversation.add_message(user_message)
        
        # 7. If `stream` param is true -> call DialClient#stream_completion()
        #    else -> call DialClient#get_completion()
        print("Assistant: ", end='', flush=True)
        if stream:
            assistant_message = await client.stream_completion(conversation.get_messages())
        else:
            assistant_message = client.get_completion(conversation.get_messages())
        
        # 8. Add generated message to history
        conversation.add_message(assistant_message)


asyncio.run(
    start(True)
)

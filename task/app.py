import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    client = DialClient(
        deployment_name='gpt-4o'
    )
    custom_client = CustomDialClient(
        deployment_name='gpt-4o'
    )
    
    client = custom_client
    conversation = Conversation()
    print('Enter System prompt or use default for empty')
    user_input = input('->').strip()
    
    if user_input:
        prompt = user_input
    else: 
        prompt = DEFAULT_SYSTEM_PROMPT
    
    print('Prompt: ' + prompt) 
    while True:
        user_input = input("Enter your message (or type 'exit' to quit): ").strip()
        if user_input.lower() == 'exit':
            print("Exiting chat.")
            break
        
        conversation.add_message(Message(Role.USER, user_input))
        
        if stream:
            message = await client.stream_completion(conversation.get_messages())
        else:
            message = client.get_completion(conversation.get_messages())
            
        print('Answer: ', message)
        conversation.add_message(message)


asyncio.run(
    start(True)
)

import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    #TODO:
    # 1.1. Create DialClient
    #    - deployment_name: available gpt model. Sample: `gpt-4o`
    #      (you can get available deployment_name via https://ai-proxy.lab.epam.com/openai/models
    #       you can import Postman collection to make a request, file in the project root `dial-basics.postman_collection.json`
    #       don't forget to add your API_KEY)
    client = DialClient(deployment_name="gpt-4o")
    # 1.2. Create CustomDialClient
    custom_client = CustomDialClient(deployment_name="gpt-4o")
    # 2. Create Conversation object
    conversation = Conversation()
    # 3. Get System prompt from console or use default -> constants.DEFAULT_SYSTEM_PROMPT and add to conversation
    #    messages. To do that use the `input()` function
    print("Use your or default system prompt")
    prompt = input("> ").strip()
    if prompt:
        conversation.add_message(Message(role=Role.SYSTEM, content=prompt))
        print("User prompt have been set")
    else:
        conversation.add_message(Message(role=Role.SYSTEM, content=DEFAULT_SYSTEM_PROMPT))
        print("System prompt have been set")
    # 4. Use infinite cycle (while True) and get yser message from console
    print("Type your message or exit for finishing conversation")
    while True:
        user_message = input("You: ")
    # 5. If user message is `exit` then stop the loop
        if user_message == "exit":
            break
    # 6. Add user message to conversation history (role 'user')
        conversation.add_message(Message(role=Role.USER, content=user_message))
    # 7. If `stream` param is true -> call DialClient#stream_completion()
    #    else -> call DialClient#get_completion()
        if stream:
            response = await client.stream_completion(conversation.get_messages())
            #response = await custom_client.stream_completion(conversation.get_messages())
        else:
            response = client.get_completion(conversation.get_messages())
            #response = custom_client.get_completion(conversation.get_messages())
    # 8. Add generated message to history
        conversation.add_message(response)
    # 9. Test it with DialClient and CustomDialClient
    # 10. In CustomDialClient add print of whole request and response to see what you send and what you get in response
        #print(f"Request: {conversation.get_messages()}")
        print(f"Response: {response.content}")


asyncio.run(
    start(True)
)

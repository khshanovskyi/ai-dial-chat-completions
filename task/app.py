import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    #TODO:
    # 1.1. Create DialClient
    # (you can get available deployment_name via https://ai-proxy.lab.epam.com/openai/models
    #  you can import Postman collection to make a request, file in the project root `dial-basics.postman_collection.json`
    #  don't forget to add your API_KEY)
    # 1.2. Create CustomDialClient
    # 2. Create Conversation object
    # 3. Get System prompt from console or use default -> constants.DEFAULT_SYSTEM_PROMPT and add to conversation
    #    messages.
    # 4. Use infinite cycle (while True) and get yser message from console
    # 5. If user message is `exit` then stop the loop
    # 6. Add user message to conversation history (role 'user')
    # 7. If `stream` param is true -> call DialClient#stream_completion()
    #    else -> call DialClient#get_completion()
    # 8. Add generated message to history
    # 9. Test it with DialClient and CustomDialClient
    # 10. In CustomDialClient add print of whole request and response to see what you send and what you get in response

    # client = DialClient("gpt-4o")
    client = CustomClient("gpt-4o")
    conversation = Conversation()
    system_prompt = input("Provide System prompt or press 'enter' to continue.\n> ").strip()
    if not system_prompt:
        system_prompt = DEFAULT_SYSTEM_PROMPT

    conversation.add_message(Message(role=Role.SYSTEM, content=system_prompt))

    print("\nType your question or 'exit' to quit.")
    while True:
        user_input = input("> ").strip()

        if user_input.lower() == "exit":
            print("Exiting the chat. Goodbye!")
            break

        if not user_input:
            continue

        user_message = Message(role=Role.USER, content=user_input)
        conversation.add_message(user_message)

        try:
            print("AI: ", end='', flush=True)
            if stream:
                assistant_message = await client.stream_completion(conversation.get_messages())
            else:
                assistant_message = client.get_completion(conversation.get_messages())
            conversation.add_message(assistant_message)
        except Exception as e:
            try:
                error_msg = str(e)
            except Exception:
                error_msg = "An error occurred (unable to display error message)"

            print(f"\nError: {error_msg}")
            continue


asyncio.run(
    start(True)
)

from app.services.chat.chat_service import (
    ChatService
)

while True:

    query = input(
        "\nAsk Question: "
    )

    if query.lower() == "exit":

        break

    response = (
        ChatService.process_message(
            query
        )
    )

    print("\nBOT RESPONSE:\n")

    print(
        response["bot_response"]
    )

    print("\nFULL RESPONSE:\n")

    print(response)
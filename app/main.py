from app.config import gemini_client
from app.services.memory_service import memory_service
from app.services.chat_service import ChatService


USER_ID = "mindforge-demo-user"


chat_service = ChatService(
    gemini_client=gemini_client,
    memory_service=memory_service,
)


def main():
    print("\n===== Mindforge AI Assistant =====")
    print("Type /exit to quit.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "/exit":
            print("Mindforge: Goodbye!")
            break

        try:
            response = chat_service.chat(
                user_message=user_input,
                user_id=USER_ID,
            )

            print(f"\nMindforge: {response}\n")

        except Exception as error:
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()
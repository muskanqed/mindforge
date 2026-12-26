
from app.config import gemini_client
from app.services.memory_service import memory_service
from app.services.chat_service import ChatService
from app.cli.interface import run_cli


USER_ID = "mindforge-demo-user"


def main():
    chat_service = ChatService(
        gemini_client=gemini_client,
        memory_service=memory_service,
    )

    run_cli(
        chat_service=chat_service,
        memory_service=memory_service,
        user_id=USER_ID,
    )


if __name__ == "__main__":
    main()

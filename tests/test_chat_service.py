
from unittest.mock import Mock

import pytest

from app.services.chat_service import ChatService


@pytest.fixture
def dependencies():
    gemini_client = Mock()
    memory_service = Mock()

    gemini_client.models.generate_content.return_value = Mock(
        text="You use JavaScript and Node.js."
    )

    service = ChatService(
        gemini_client=gemini_client,
        memory_service=memory_service,
    )

    return service, gemini_client, memory_service


def test_chat_generates_response(dependencies):
    service, gemini, memory = dependencies

    response = service.chat(
        user_message="What language do I use?",
        user_id="user-123",
    )

    assert response == "You use JavaScript and Node.js."

    gemini.models.generate_content.assert_called_once()
    memory.search_memory.assert_called_once()
    memory.add_memory.assert_called_once()


def test_chat_maintains_session_history(dependencies):
    service, _, _ = dependencies

    service.chat("I use Python.", "user-123")
    service.chat("What language do I use?", "user-123")

    history = service.sessions["user-123"]

    assert len(history) == 4
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_sessions_are_isolated(dependencies):
    service, _, _ = dependencies

    service.chat("Hello from user one", "user-1")
    service.chat("Hello from user two", "user-2")

    assert "user-1" in service.sessions
    assert "user-2" in service.sessions

    assert service.sessions["user-1"] != service.sessions["user-2"]


def test_clear_session(dependencies):
    service, _, _ = dependencies

    service.chat("Hello", "user-123")
    service.clear_session("user-123")

    assert "user-123" not in service.sessions


def test_empty_message_is_rejected(dependencies):
    service, _, _ = dependencies

    with pytest.raises(ValueError):
        service.chat("", "user-123")


def test_memory_failure_does_not_prevent_chat(dependencies):
    service, _, memory = dependencies

    memory.search_memory.side_effect = Exception("Qdrant unavailable")

    response = service.chat(
        "Hello",
        "user-123",
    )

    assert response == "You use JavaScript and Node.js."


def test_user_message_is_saved_without_assistant_message(dependencies):
    service, _, memory = dependencies

    service.chat("I use Python.", "user-123")

    saved_messages = memory.add_memory.call_args.kwargs["messages"]

    assert len(saved_messages) == 1
    assert saved_messages[0]["role"] == "user"

from unittest.mock import Mock

import pytest

from app.services.memory_service import MemoryService


@pytest.fixture
def mock_memory():
    return Mock()


@pytest.fixture
def service(mock_memory):
    return MemoryService(mock_memory)


def test_add_memory(service, mock_memory):
    messages = [{"role": "user", "content": "I use Python"}]

    service.add_memory(messages, "user-123")

    mock_memory.add.assert_called_once_with(
        messages=messages,
        user_id="user-123",
        infer=True,
    )


def test_search_memory(service, mock_memory):
    service.search_memory("programming language", "user-123")

    mock_memory.search.assert_called_once_with(
        query="programming language",
        filters={"user_id": "user-123"},
        top_k=5,
    )


def test_get_all_memories(service, mock_memory):
    service.get_all_memories("user-123")

    mock_memory.get_all.assert_called_once_with(user_id="user-123")


def test_delete_memory(service, mock_memory):
    service.delete_memory("memory-123")

    mock_memory.delete.assert_called_once_with(memory_id="memory-123")


def test_delete_all_memories(service, mock_memory):
    service.delete_all_memories("user-123")

    mock_memory.delete_all.assert_called_once_with(user_id="user-123")


def test_add_memory_without_user_id(service):
    with pytest.raises(ValueError):
        service.add_memory(
            [{"role": "user", "content": "Hello"}],
            None,
        )


def test_search_memory_with_empty_query(service):
    with pytest.raises(ValueError):
        service.search_memory("", "user-123")


def test_search_memory_filters_by_user_id(service, mock_memory):
    service.search_memory(
        query="programming language",
        user_id="user-A",
    )

    mock_memory.search.assert_called_once_with(
        query="programming language",
        filters={"user_id": "user-A"},
        top_k=5,
    )

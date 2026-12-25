from app.config import memory


class MemoryService:
    def __init__(self, memory_client):
        self.memory = memory_client

    def add_memory(self, messages, user_id, metadata=None):
        if not user_id:
            raise ValueError("user_id is required")

        if not messages:
            raise ValueError("messages cannot be empty")

        kwargs = {
            "messages": messages,
            "user_id": user_id,
            "infer": True,
        }

        if metadata is not None:
            kwargs["metadata"] = metadata

        return self.memory.add(**kwargs)

    def search_memory(self, query, user_id, limit=5):
        if not user_id:
            raise ValueError("user_id is required")

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty")

        return self.memory.search(
            query=query,
            filters={"user_id": user_id},
            top_k=limit,
        )

    def get_all_memories(self, user_id):
        if not user_id:
            raise ValueError("user_id is required")

        return self.memory.get_all(user_id=user_id)

    def delete_memory(self, memory_id):
        if not memory_id:
            raise ValueError("memory_id is required")

        return self.memory.delete(memory_id=memory_id)

    def delete_all_memories(self, user_id):
        if not user_id:
            raise ValueError("user_id is required")

        return self.memory.delete_all(user_id=user_id)
        """
        Store conversation messages as memories.

        Mem0 uses its LLM to extract and manage useful facts
        when infer=True.
        """
        if not user_id:
            raise ValueError("user_id is required")

        if not messages:
            raise ValueError("messages cannot be empty")

        return self.memory.add(
            messages=messages, user_id=user_id, metadata=metadata, infer=True
        )

    def search_memory(self, query, user_id, limit=5):
        """
        Retrieve relevant memories belonging to a specific user.
        """
        if not user_id:
            raise ValueError("user_id is required")

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty")

        return self.memory.search(
            query=query, filters={"user_id": user_id}, top_k=limit
        )


# Create one reusable service instance
memory_service = MemoryService(memory)

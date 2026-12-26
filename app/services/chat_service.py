import logging

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(
        self,
        gemini_client,
        memory_service,
        model="gemini-3.5-flash-lite",
        history_limit=10,
    ):
        self.gemini_client = gemini_client
        self.memory_service = memory_service
        self.model = model
        self.history_limit = history_limit

        # Stores recent conversation history in application memory.
        # Key = user_id, Value = list of messages.
        self.sessions = {}

    def _get_session_history(self, user_id):
        return self.sessions.get(user_id, [])

    def clear_session(self, user_id):
      if not user_id:
        raise ValueError("user_id is required")

      self.sessions.pop(user_id, None)

    def _format_memories(self, search_result):
        """Convert Mem0 search results into readable text."""

        if isinstance(search_result, dict):
            memories = search_result.get("results", [])
        elif isinstance(search_result, list):
            memories = search_result
        else:
            return ""

        formatted = []

        for item in memories:
            if isinstance(item, dict):
                memory_text = (
                    item.get("memory")
                    or item.get("text")
                    or item.get("content")
                )
            else:
                memory_text = str(item)

            if memory_text:
                formatted.append(f"- {memory_text}")

        return "\n".join(formatted)

    def _build_prompt(self, user_message, history, memories):
        """Build the complete prompt sent to Gemini."""

        history_text = ""

        for message in history:
            role = message["role"].upper()
            history_text += f"{role}: {message['content']}\n"

        memory_context = memories if memories else "No relevant memories found."

    
        return f"""
        
You are Mindforge, a personal AI assistant.

Instructions:
- Answer the user's latest message clearly and accurately.
- Use the retrieved memories when they are relevant.
- Use conversation history to understand follow-up questions.
- Do not invent personal facts about the user.
- Retrieved memories are contextual information, not guaranteed truth.
- If you do not have enough information, say so.

LONG-TERM USER MEMORIES:
{memory_context}

RECENT CONVERSATION:
{history_text if history_text else "No previous messages."}

LATEST USER MESSAGE:
{user_message}

ASSISTANT:
"""

    def chat(self, user_message, user_id):
        if not user_id:
            raise ValueError("user_id is required")

        if not user_message or not user_message.strip():
            raise ValueError("Message cannot be empty")

        user_message = user_message.strip()

        # 1. Retrieve recent conversation history.
        history = self._get_session_history(user_id)

        # 2. Retrieve relevant long-term memories.
        memories = ""

        try:
            search_result = self.memory_service.search_memory(
                query=user_message,
                user_id=user_id,
                limit=5,
            )

            memories = self._format_memories(search_result)

        except Exception:
            logger.exception("Memory retrieval failed")

        # 3. Build the prompt.
        prompt = self._build_prompt(
            user_message=user_message,
            history=history,
            memories=memories,
        )

        # 4. Generate response using Gemini.
        response = self.gemini_client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        assistant_message = response.text

        if not assistant_message:
            raise RuntimeError("Gemini returned an empty response")

        # 5. Update short-term conversation history.
        history.extend([
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": assistant_message},
        ])

        self.sessions[user_id] = history[-self.history_limit:]

        # 6. Save only the user's message to long-term memory.
        # Never automatically store the assistant's generated response
        # as a user fact.
        try:
            self.memory_service.add_memory(
                messages=[
                    {"role": "user", "content": user_message}
                ],
                user_id=user_id,
                metadata={"source": "mindforge_chat"},
            )

        except Exception:
            logger.exception("Failed to save user message to memory")

      

        return assistant_message
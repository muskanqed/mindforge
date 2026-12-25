
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import memory


# Load environment variables
load_dotenv(".env", override=True)

google_api_key = os.getenv("GOOGLE_API_KEY")

if not google_api_key:
    raise ValueError("GOOGLE_API_KEY is missing from .env")


# Initialize Gemini client
gemini_client = genai.Client(api_key=google_api_key)

GEMINI_MODEL = "gemini-3.5-flash-lite"


def chat_with_memories(
    message: str,
    user_id: str = "default_user"
) -> str:

    # 1. Retrieve relevant memories from Mem0
    relevant_memories = memory.search(
        query=message,
        filters={"user_id": user_id},
        limit=3
    )

    memories_str = "\n".join(
        f"- {entry['memory']}"
        for entry in relevant_memories["results"]
    )

    print("\nRelevant memories:")
    print(memories_str or "No relevant memories found.")

    # 2. Generate assistant response using Gemini
    system_prompt = f"""
    You are a helpful AI assistant.

    Answer the user's question using the conversation
    and relevant memories when applicable.

    User Memories:
    {memories_str}

    If no relevant memories exist, answer normally.
    Do not invent personal information.
    """

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=message,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.7
        )
    )

    assistant_response = response.text

    if not assistant_response:
        raise RuntimeError("Gemini returned an empty response.")

    # 3. Store the conversation in Mem0
    conversation = [
        {"role": "user", "content": message},
        {"role": "assistant", "content": assistant_response}
    ]

    memory.add(
        conversation,
        user_id=user_id,
        metadata={"source": "demo"}
    )

    return assistant_response


def main():

    print("Chat with AI powered by Gemini + Mem0")
    print("Type 'exit' to quit.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if not user_input:
            continue

        try:
            response = chat_with_memories(user_input)
            print(f"\nAI: {response}\n")

        except Exception as error:
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()

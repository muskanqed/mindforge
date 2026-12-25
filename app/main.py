
from app.services.memory_service import memory_service


USER_ID = "mindforge-demo-user"


def main():
    print("\nMindforge Memory System")
    print("Enter a message to save it as a memory.")
    print("Use /search <query> to search memories.")
    print("Use /exit to quit.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "/exit":
            print("Goodbye!")
            break

        if user_input.startswith("/search "):
            query = user_input[len("/search "):].strip()

            try:
                results = memory_service.search_memory(
                    query=query,
                    user_id=USER_ID,
                    limit=5
                )

                print("\nRetrieved memories:")
                print(results)

            except Exception as error:
                print(f"Search failed: {error}")

            continue

        try:
            result = memory_service.add_memory(
                messages=[
                    {
                        "role": "user",
                        "content": user_input
                    }
                ],
                user_id=USER_ID
            )

            print("\nMemory storage result:")
            print(result)

        except Exception as error:
            print(f"Memory storage failed: {error}")


if __name__ == "__main__":
    main()

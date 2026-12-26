
def display_memories(memory_service, user_id):
    try:
        result = memory_service.get_all_memories(user_id)

        memories = (
            result.get("results", [])
            if isinstance(result, dict)
            else result
        )

        if not memories:
            print("\nNo memories found.\n")
            return

        print("\n===== Stored Memories =====")

        for item in memories:
            if isinstance(item, dict):
                memory_id = item.get("id", "Unknown ID")
                content = item.get("memory") or item.get("text", "")
                print(f"\nID: {memory_id}")
                print(f"Memory: {content}")

        print()

    except Exception as error:
        print(f"\nCould not retrieve memories: {error}\n")


def run_cli(chat_service, memory_service, user_id):
    print("\n===== Mindforge AI Assistant =====")
    print("Commands:")
    print("  /memories       View stored memories")
    print("  /forget <id>    Delete one memory")
    print("  /clear          Delete all stored memories")
    print("  /new            Start a fresh conversation")
    print("  /exit           Exit Mindforge\n")

    while True:
        try:
            user_input = input("You: ").strip()

            if not user_input:
                continue

            if user_input.lower() == "/exit":
                print("Mindforge: Goodbye!")
                break

            if user_input == "/memories":
                display_memories(memory_service, user_id)
                continue

            if user_input.startswith("/forget "):
                memory_id = user_input[len("/forget "):].strip()

                if not memory_id:
                    print("Usage: /forget <memory_id>")
                    continue

                try:
                    result = memory_service.delete_memory(memory_id)
                    print(f"Memory deletion result: {result}\n")
                except Exception as error:
                    print(f"Could not delete memory: {error}\n")

                continue

            if user_input == "/clear":
                confirmation = input(
                    "Delete ALL long-term memories for this user? (yes/no): "
                ).strip().lower()

                if confirmation == "yes":
                    try:
                        result = memory_service.delete_all_memories(user_id)
                        chat_service.clear_session(user_id)
                        print(f"All memories cleared: {result}\n")
                    except Exception as error:
                        print(f"Could not clear memories: {error}\n")
                else:
                    print("Memory deletion cancelled.\n")

                continue

            if user_input == "/new":
                chat_service.clear_session(user_id)
                print("Started a new conversation. Long-term memories are unchanged.\n")
                continue

            if user_input.startswith("/"):
                print("Unknown command. Type /exit to quit.\n")
                continue

            try:
                response = chat_service.chat(
                    user_message=user_input,
                    user_id=user_id,
                )

                print(f"\nMindforge: {response}\n")

            except Exception as error:
                print(f"\nChat failed: {error}\n")

        except KeyboardInterrupt:
            print("\nMindforge: Goodbye!")
            break

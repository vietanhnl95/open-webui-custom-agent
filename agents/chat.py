from exceptions import HandoffRequired


def run_chat(agent, banner: str = "Strands agent ready. Type 'exit' or 'quit' to stop.\n") -> None:
    """Run an interactive multi-turn chat loop with a Strands agent."""
    print(banner)

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break

        try:
            response = agent(user_input)
            print(f"Agent: {response}\n")
        except HandoffRequired as e:
            print(f"Agent needs clarification: {e.question}")
            answer = input("Your answer: ").strip()
            response = agent(answer)
            print(f"Agent: {response}\n")

import os

from strands import Agent
from strands.models.openai import OpenAIModel
from tools.handoff_tools import handoff_to_user
from tools.email_tools import send_email, confirm_send_email
from agents.chat import run_chat


def create_handoff_agent() -> Agent:
    """Create the handoff demo agent so other modules can import it."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Please set the OPENAI_API_KEY environment variable before running this script."
        )

    model = OpenAIModel(
        client_args={"api_key": api_key},
        model_id="gpt-4.1",
        params={"temperature": 0.2, "max_tokens": 2048},
    )

    return Agent(
        model=model,
        tools=[
            handoff_to_user,
            send_email,
            confirm_send_email
            ],
        system_prompt=(
            "You are a helpful assistant with human-in-the-loop support. "
            "When required details are missing, unclear, or need confirmation, "
            "use the handoff_to_user tool to ask concise follow-up questions. "
            "After the user replies, continue the task.\n\n"
            "When the user asks you to send an email, collect the recipient, "
            "subject, and body (ask via handoff_to_user for any missing fields), "
            "then call send_email to request confirmation. "
            "Once the user replies, call confirm_send_email with confirmed=True "
            "to send or confirmed=False to cancel."
        ),
    )


def main() -> None:
    """
    Demo script for Strands `handoff_to_user`.

    What this demonstrates:
    - The agent can delegate to a human when it needs clarification.
    - The human can answer in the same interactive chat session.
    """
    agent = create_handoff_agent()
    run_chat(
        agent,
        banner=(
            "Handoff demo ready. Type 'exit' or 'quit' to stop.\n\n"
            "Try this first message:\n"
            "  Plan a 3-day trip for me next month. "
            "Ask me for any missing preferences using handoff_to_user.\n"
        ),
    )


if __name__ == "__main__":
    main()

from strands import tool
from exceptions import HandoffRequired


@tool
def handoff_to_user(question: str) -> str:
    """
    Ask the human user a clarifying question and wait for their response.
    Use this when required details are missing, unclear, or need confirmation.

    Args:
        question: The question to ask the user.

    Returns:
        The user's answer (when running interactively).
    """
    raise HandoffRequired(question)

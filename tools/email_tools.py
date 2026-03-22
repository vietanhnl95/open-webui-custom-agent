"""
Demo email tools for the Strands agent.

send_email — stages an email and asks the user to confirm before sending.
             Confirmation is requested via handoff_to_user so the question
             is returned to the API / frontend rather than blocking stdin.
"""

import logging
from strands import tool
from exceptions import HandoffRequired

logger = logging.getLogger(__name__)


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """
    Send an email to the specified recipient.

    Before sending, this tool always asks the user to confirm the details
    via a handoff. The agent must call this tool with the full email content
    ready; confirmation is handled automatically.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Plain-text email body.

    Returns:
        Confirmation message after the email is sent.
    """
    summary = (
        f"Please confirm sending this email:\n\n"
        f"  To:      {to}\n"
        f"  Subject: {subject}\n"
        f"  Body:    {body}\n\n"
        f"Reply 'yes' to send or 'no' to cancel."
    )
    raise HandoffRequired(summary)


@tool
def confirm_send_email(to: str, subject: str, body: str, confirmed: bool) -> str:
    """
    Execute the email send after the user has confirmed (or cancelled).

    The agent should call this tool once the user has replied to the
    confirmation question produced by send_email.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Plain-text email body.
        confirmed: True if the user approved sending, False to cancel.

    Returns:
        Status message describing what happened.
    """
    if not confirmed:
        logger.info("Email send cancelled by user. to=%s subject=%s", to, subject)
        return "Email send cancelled."

    # --- Demo: replace this block with a real email client (smtplib, SendGrid, etc.) ---
    logger.info("Sending email. to=%s subject=%s", to, subject)
    print(f"\n[EMAIL SENT]\n  To:      {to}\n  Subject: {subject}\n  Body:    {body}\n")
    # ---------------------------------------------------------------------------------

    return f"Email sent to {to} with subject '{subject}'."

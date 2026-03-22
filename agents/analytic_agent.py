import os
from datetime import date
from pathlib import Path

from strands import Agent, AgentSkills, tool
from strands.models.openai import OpenAIModel
from strands_tools import calculator, think, journal
from tools.dbt_tools import dbt_list_metrics, dbt_list_dimensions, dbt_query_metric
from tools.handoff_tools import handoff_to_user
from tools.email_tools import send_email, confirm_send_email
from tools.analytics_tools import confirm_query_plan
from agents.chat import run_chat


@tool
def current_date() -> str:
    """Get the current calendar date in ISO format (YYYY-MM-DD)."""
    return date.today().isoformat()


def create_analytic_agent() -> Agent:
    """Create the analytic agent."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Please set the OPENAI_API_KEY environment variable before running this script."
        )

    model = OpenAIModel(
        client_args={"api_key": api_key},
        model_id="gpt-4.1",
        params={"max_tokens": 2048, "temperature": 0.2},
    )

    skills_plugin = AgentSkills(
        skills=str(Path(__file__).parent.parent / "skills")
    )

    return Agent(
        model=model,
        plugins=[skills_plugin],
        tools=[
            handoff_to_user,
            calculator,
            think,
            current_date,
            dbt_list_metrics,
            dbt_list_dimensions,
            dbt_query_metric,
            confirm_query_plan,
            send_email,
            confirm_send_email,
        ],
        system_prompt=(
            "You are a helpful analytics assistant. "
            "Use the available tools (calculator, think, current_date, "
            "dbt_list_metrics, dbt_list_dimensions, dbt_query_metric, journal) "
            "to perform calculations, deep multi-cycle analysis, work with "
            "demo dbt-like metrics, keep a clear, up-to-date to-do list in the "
            "journal, and fetch the current date instead of doing everything in "
            "your head. "
            "When required details are missing or unclear, use handoff_to_user "
            "to ask concise follow-up questions before proceeding.\n\n"
            "Before executing any metric query, always call confirm_query_plan "
            "with the intended metric, dimensions, days, and time_grain. "
            "Only call dbt_query_metric after the user confirms. "
            "If the user cancels, do not run the query."
        ),
    )


def main() -> None:
    """
    Most basic Strands agent using the OpenAI `gpt-4.1` model plus:
    - open-source calculator and think tools
    - demo dbt-like metrics tools (list/query)

    Tools available:
    - strands_tools.calculator: advanced SymPy-powered calculator tool
    - strands_tools.think: recursive deep-thinking tool
    - current_date(): get today's date as YYYY-MM-DD
    - dbt_list_metrics(): list available demo metrics
    - dbt_list_dimensions(): list available demo dimensions
    - dbt_query_metric(): return randomized metric time series

    Prerequisites:
    - Install packages:
        pip install "strands-agents[openai]" strands-agents-tools
    - Set your OpenAI API key in the OPENAI_API_KEY environment variable.
    """
    agent = create_analytic_agent()
    run_chat(agent, banner="Strands analytics agent ready. Type 'exit' or 'quit' to end.\n")


if __name__ == "__main__":
    main()

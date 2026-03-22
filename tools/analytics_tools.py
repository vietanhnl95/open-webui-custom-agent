from strands import tool
from exceptions import HandoffRequired


@tool
def confirm_query_plan(
    metric: str,
    dimensions: list[str] | None = None,
    days: int = 7,
    time_grain: str = "day",
) -> str:
    """
    Present the query plan to the user and ask for confirmation before executing.

    Call this tool before running dbt_query_metric whenever the user has not
    explicitly specified all query parameters, or when the query scope is large.
    After the user confirms, proceed to call dbt_query_metric with the same
    parameters. If the user cancels, do not run the query.

    Args:
        metric: The metric name that will be queried (e.g. "revenue").
        dimensions: Optional list of dimensions to break down by.
        days: Number of days of historical data to fetch.
        time_grain: Aggregation grain, e.g. "day" or "week".

    Returns:
        User confirmation or cancellation (when running interactively).
    """
    dim_line = (
        f"  Dimensions: {', '.join(dimensions)}" if dimensions else "  Dimensions: none (total)"
    )
    plan = (
        f"Query plan:\n\n"
        f"  Metric:     {metric}\n"
        f"{dim_line}\n"
        f"  Period:     last {days} {time_grain}(s)\n"
        f"  Time grain: {time_grain}\n\n"
        f"Reply 'yes' to run this query or 'no' to cancel."
    )
    raise HandoffRequired(plan)

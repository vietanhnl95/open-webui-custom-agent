import random
from datetime import datetime, timedelta

from strands import tool


@tool(
    name="dbt_list_metrics",
    description="List available dbt-style metrics for a given project, similar to a dbt metrics registry.",
)
def dbt_list_metrics(project: str = "demo_project") -> list[str]:
    """List available dbt-style metrics for a given project.

    Args:
        project: Logical project name (for demo purposes only).
    """
    return [
        "revenue",
        "orders",
        "active_users",
        "conversion_rate",
    ]


@tool(
    name="dbt_list_dimensions",
    description="List available dbt-style dimensions (e.g. country, device) for a given project.",
)
def dbt_list_dimensions(project: str = "demo_project") -> list[str]:
    """List available dbt-style dimensions for a given project.

    Args:
        project: Logical project name (for demo purposes only).
    """
    return [
        "country",
        "device_type",
        "traffic_source",
        "plan_tier",
    ]


@tool(
    name="dbt_query_metric",
    description=(
        "Query a dbt-style metric over a recent time window and return a randomized time series, "
        "useful for demo/preview purposes."
    ),
)
def dbt_query_metric(
    metric_name: str,
    days: int = 7,
    time_grain: str = "day",
) -> dict:
    """Query a dbt-style metric and return randomized values.

    This mimics a dbt metrics MCP server by returning fake,
    but structured, metric data over a recent time window.

    Args:
        metric_name: Name of the metric to query (e.g. "revenue").
        days: How many recent days of data to return.
        time_grain: Currently only "day" is supported; kept for API shape.

    Returns:
        A dictionary containing the metric name, grain, and a list of
        timestamped random values.
    """
    today = datetime.utcnow().date()
    series = []

    for i in range(days):
        day = today - timedelta(days=(days - 1 - i))
        value = round(random.uniform(100.0, 5000.0), 2)
        series.append(
            {
                "date": day.isoformat(),
                "value": value,
            }
        )

    return {
        "metric_name": metric_name,
        "time_grain": time_grain,
        "points": series,
    }

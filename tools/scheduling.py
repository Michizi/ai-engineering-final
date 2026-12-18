"""Deterministic scheduling calculations used by the Project Planner."""

import math


def calculate_capacity(weeks: int, hours_per_week: float) -> dict:
    """Calculate total available working hours for a project.

    Args:
        weeks: Number of project weeks (positive integer).
        hours_per_week: Available working hours in each week (positive number).

    Returns:
        A dictionary containing the inputs and total available hours.
    """
    if isinstance(weeks, bool) or not isinstance(weeks, int) or weeks <= 0:
        raise ValueError("weeks must be a positive integer")
    if isinstance(hours_per_week, bool) or not isinstance(
        hours_per_week, (int, float)
    ):
        raise ValueError("hours_per_week must be a number")
    if not math.isfinite(hours_per_week) or hours_per_week <= 0:
        raise ValueError("hours_per_week must be a finite positive number")

    total_hours = weeks * float(hours_per_week)
    return {
        "weeks": weeks,
        "hours_per_week": float(hours_per_week),
        "total_available_hours": total_hours,
    }

"""Statistics for packet-correlation results."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean, median, pstdev

from wirebond.models import PacketComparisonResult


@dataclass(frozen=True)
class MatchStatistics:
    """Summary statistics for matched packet timestamp deltas."""

    matched: int
    only_a: int
    only_b: int

    eligible_a: int
    eligible_b: int

    match_rate_a: float
    match_rate_b: float

    median_delta_ms: float | None
    mean_delta_ms: float | None
    stddev_delta_ms: float | None

    p25_delta_ms: float | None
    p75_delta_ms: float | None
    p95_delta_ms: float | None

    iqr_delta_ms: float | None

    min_delta_ms: float | None
    max_delta_ms: float | None


def _percentile(
    values: list[float],
    percentile: float,
) -> float | None:
    """Calculate a percentile using linear interpolation."""

    if not values:
        return None

    ordered = sorted(values)

    if len(ordered) == 1:
        return ordered[0]

    position = (len(ordered) - 1) * percentile

    lower_index = int(position)
    upper_index = min(
        lower_index + 1,
        len(ordered) - 1,
    )

    fraction = position - lower_index

    lower_value = ordered[lower_index]
    upper_value = ordered[upper_index]

    return (
        lower_value
        + ((upper_value - lower_value) * fraction)
    )


def calculate_match_statistics(
    comparison: PacketComparisonResult,
) -> MatchStatistics:
    """Calculate timestamp and coverage statistics."""

    deltas_ms = [
        match.transit_time_seconds * 1000
        for match in comparison.matched
        if match.transit_time_seconds is not None
    ]

    p25 = _percentile(deltas_ms, 0.25)
    p75 = _percentile(deltas_ms, 0.75)
    p95 = _percentile(deltas_ms, 0.95)

    iqr = None

    if p25 is not None and p75 is not None:
        iqr = p75 - p25

    match_rate_a = (
        comparison.matched_count / comparison.eligible_a
        if comparison.eligible_a > 0
        else 0.0
    )

    match_rate_b = (
        comparison.matched_count / comparison.eligible_b
        if comparison.eligible_b > 0
        else 0.0
    )

    return MatchStatistics(
        matched=comparison.matched_count,
        only_a=comparison.only_a_count,
        only_b=comparison.only_b_count,
        eligible_a=comparison.eligible_a,
        eligible_b=comparison.eligible_b,
        match_rate_a=match_rate_a,
        match_rate_b=match_rate_b,
        median_delta_ms=(
            median(deltas_ms)
            if deltas_ms
            else None
        ),
        mean_delta_ms=(
            mean(deltas_ms)
            if deltas_ms
            else None
        ),
        stddev_delta_ms=(
            pstdev(deltas_ms)
            if len(deltas_ms) >= 2
            else 0.0
            if deltas_ms
            else None
        ),
        p25_delta_ms=p25,
        p75_delta_ms=p75,
        p95_delta_ms=p95,
        iqr_delta_ms=iqr,
        min_delta_ms=(
            min(deltas_ms)
            if deltas_ms
            else None
        ),
        max_delta_ms=(
            max(deltas_ms)
            if deltas_ms
            else None
        ),
    )

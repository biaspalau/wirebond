"""Statistics for packet-correlation results."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean, median

from wirebond.models import PacketComparisonResult


# @dataclass(frozen=True)
# class MatchStatistics:
#     matched: int
#     only_a: int
#     only_b: int
#     eligible_a: int
#     eligible_b: int

#     match_rate_a: float

#     median_delta_ms: float | None
#     mean_delta_ms: float | None
#     min_delta_ms: float | None
#     max_delta_ms: float | None

@dataclass(frozen=True)
class MatchStatistics:
    matched: int
    only_a: int
    only_b: int
    eligible_a: int
    eligible_b: int

    match_rate_a: float

    median_delta_ms: float | None
    mean_delta_ms: float | None
    min_delta_ms: float | None
    max_delta_ms: float | None
    p95_delta_ms: float | None

def _percentile(values: list[float], percentile: float) -> float | None:
    """Calculate a simple nearest-rank percentile."""
    if not values:
        return None

    ordered = sorted(values)

    index = int(round((len(ordered) - 1) * percentile))

    return ordered[index]


def calculate_match_statistics(
    comparison: PacketComparisonResult,
) -> MatchStatistics:
    """Calculate summary statistics from packet correlation."""
    deltas_ms = [
        match.transit_time_seconds * 1000
        for match in comparison.matched
        if match.transit_time_seconds is not None
    ]

    return MatchStatistics(
        matched=comparison.matched_count,
        only_a=comparison.only_a_count,
        only_b=comparison.only_b_count,
        eligible_a=comparison.eligible_a,
        eligible_b=comparison.eligible_b,
        match_rate_a=comparison.match_rate_a,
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
        p95_delta_ms=(
            _percentile(deltas_ms, 0.95)
            if deltas_ms
            else None
        ),
    )


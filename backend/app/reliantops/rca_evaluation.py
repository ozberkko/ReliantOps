"""Ranking metrics and ground truth for RCA (Protocol Section 5.2)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class RankMetrics:
    n_cases: int  # 0 for expected values (B0)
    top1: float
    top3: float
    hit5: float
    avg5: float
    mrr: float


def ground_truth_service(case_name: str) -> str:
    """'re2tt_ts-auth-service_cpu_1' -> 'ts-auth-service'."""
    parts = case_name.split("_")
    if len(parts) != 4 or parts[0] != "re2tt":
        raise ValueError(f"unexpected case name: {case_name}")
    return parts[1]


def position_of(ranking: Sequence[str], truth: str) -> int | None:
    """1-based rank of the ground-truth service; None if it is not ranked."""
    return ranking.index(truth) + 1 if truth in ranking else None


def summarize_rankings(positions: Sequence[int | None]) -> RankMetrics:
    """None (no valid ranking) stays in the denominator and counts as zero."""
    if not positions:
        raise ValueError("no cases to summarize")
    n = len(positions)

    def top(k: int) -> float:
        return sum(p is not None and p <= k for p in positions) / n

    return RankMetrics(
        n_cases=n,
        top1=top(1),
        top3=top(3),
        hit5=top(5),
        avg5=sum(top(k) for k in range(1, 6)) / 5,
        mrr=sum(1 / p for p in positions if p is not None) / n,
    )


def b0_expected(n_candidates: int) -> RankMetrics:
    """Expected metrics of a uniformly random ranking (closed form)."""
    n = n_candidates

    def top(k: int) -> float:
        return min(k, n) / n

    harmonic = sum(1 / p for p in range(1, n + 1))
    return RankMetrics(
        n_cases=0,
        top1=top(1),
        top3=top(3),
        hit5=top(5),
        avg5=sum(top(k) for k in range(1, 6)) / 5,
        mrr=harmonic / n,
    )
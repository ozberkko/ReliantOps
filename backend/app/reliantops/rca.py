"""Evidence and ranking helpers for RCA (docs/research/rca_rule_v1.md)."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from reliantops.detectors.zscore import ZScoreDetector


def candidate_services(columns: Sequence[str]) -> list[str]:
    """Sorted service prefixes of the metric columns (the 68 candidates)."""
    return sorted({name.split("_", 1)[0] for name in columns})


def service_table(
    detector: ZScoreDetector, X: np.ndarray, candidates: Sequence[str]
) -> np.ndarray:
    """(T, S) maximum |z| over the usable columns of each candidate service.

    A candidate without usable columns stays at 0.
    """
    if detector.columns is None:
        raise ValueError("column names are required")
    index = {service: i for i, service in enumerate(candidates)}
    names = np.array(detector.columns)[detector.usable_]
    deviation = detector._deviation(X)
    table = np.zeros((X.shape[0], len(candidates)))
    for j, name in enumerate(names):
        i = index[name.split("_", 1)[0]]
        table[:, i] = np.maximum(table[:, i], deviation[:, j])
    return table


def rank_candidates(scores: np.ndarray, candidates: Sequence[str]) -> list[str]:
    """Highest score first; ties by alphabetical service name."""
    if list(candidates) != sorted(candidates):
        raise ValueError("candidates must be sorted alphabetically")
    if len(scores) != len(candidates):
        raise ValueError("one score per candidate is required")
    order = np.argsort(-scores, kind="stable")
    return [candidates[i] for i in order]
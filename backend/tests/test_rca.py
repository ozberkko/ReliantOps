"""Tests for RCA evidence and ranking helpers."""

import numpy as np
import pytest
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.rca import (
    candidate_services,
    competition_ranks,
    fuse_scores,
    onset_scores,
    rank_candidates,
    service_table,
)

COLUMNS = ["a_cpu", "a_mem", "b_cpu", "c_cpu"]


def fitted() -> ZScoreDetector:
    rng = np.random.default_rng(0)
    reference = rng.normal(size=(500, 4))
    reference[:, 3] = 1.0  # constant column: not usable
    detector = ZScoreDetector(COLUMNS)
    detector.fit(reference)
    return detector


def test_candidate_services_are_sorted_and_unique() -> None:
    assert candidate_services(["b_x", "a_y", "a_z"]) == ["a", "b"]


def test_service_table_takes_the_maximum_over_a_services_columns() -> None:
    X = np.zeros((3, 4))
    X[:, 3] = 1.0
    X[1, 1] = 10.0  # a_mem at t=1
    table = service_table(fitted(), X, ["a", "b", "c"])
    assert table.shape == (3, 3)
    assert table[1, 0] > 5 > table[0, 0]
    assert table[1, 1] < 5
    assert table[:, 2].tolist() == [0.0, 0.0, 0.0]


def test_service_table_rejects_unknown_service() -> None:
    with pytest.raises(KeyError):
        service_table(fitted(), np.zeros((2, 4)), ["a"])


def test_ties_are_broken_alphabetically() -> None:
    ranking = rank_candidates(np.array([1.0, 3.0, 3.0, 0.0]), ["a", "b", "c", "d"])
    assert ranking == ["b", "c", "a", "d"]


def test_ranking_input_is_validated() -> None:
    with pytest.raises(ValueError):
        rank_candidates(np.zeros(2), ["b", "a"])
    with pytest.raises(ValueError):
        rank_candidates(np.zeros(3), ["a", "b"])

def test_competition_ranks_share_the_best_rank_of_ties() -> None:
    ranks = competition_ranks(np.array([3.0, 3.0, 1.0, -np.inf, -np.inf]))
    assert ranks.tolist() == [1, 1, 3, 4, 4]


def test_onset_scores_prefer_earlier_onset_and_put_no_onset_last() -> None:
    table = np.zeros((4, 3))
    table[3, 0] = 20.0  # a reaches tau at row 3
    table[1, 1] = 20.0  # b reaches tau at row 1; c never
    scores = onset_scores(table, 17.0)
    assert scores.tolist() == [-3.0, -1.0, -np.inf]
    assert rank_candidates(scores, ["a", "b", "c"]) == ["b", "a", "c"]


def test_fusion_follows_the_reciprocal_rank_formula() -> None:
    first = np.array([3.0, 2.0, 1.0])
    second = np.array([1.0, 3.0, 2.0])
    fused = fuse_scores([first, second])
    assert fused[1] == pytest.approx(1 / 62 + 1 / 61)
    assert rank_candidates(fused, ["x", "y", "z"]) == ["y", "x", "z"]


def test_services_without_onset_share_one_rank() -> None:
    scores = onset_scores(np.zeros((3, 4)), 17.0)
    assert competition_ranks(scores).tolist() == [1, 1, 1, 1]
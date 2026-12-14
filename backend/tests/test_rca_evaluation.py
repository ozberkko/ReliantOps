"""Tests for RCA ranking metrics."""

import pytest
from reliantops.rca_evaluation import (
    b0_expected,
    ground_truth_service,
    position_of,
    summarize_rankings,
)


def test_ground_truth_service() -> None:
    assert ground_truth_service("re2tt_ts-auth-service_cpu_1") == "ts-auth-service"
    with pytest.raises(ValueError):
        ground_truth_service("bad_name")


def test_position_of() -> None:
    assert position_of(["a", "b", "c"], "b") == 2
    assert position_of(["a", "b", "c"], "z") is None


def test_metrics_keep_missing_rankings_in_the_denominator() -> None:
    m = summarize_rankings([1, 3, None, 6])
    assert m.n_cases == 4
    assert m.top1 == 0.25
    assert m.top3 == 0.5
    assert m.hit5 == 0.5
    assert m.avg5 == pytest.approx(0.4)
    assert m.mrr == pytest.approx((1 + 1 / 3 + 1 / 6) / 4)


def test_b0_equals_uniform_positions() -> None:
    expected = b0_expected(68)
    uniform = summarize_rankings(list(range(1, 69)))
    assert expected.top1 == pytest.approx(1 / 68)
    for field in ("top1", "top3", "hit5", "avg5", "mrr"):
        assert getattr(expected, field) == pytest.approx(getattr(uniform, field))


def test_no_cases_raises() -> None:
    with pytest.raises(ValueError):
        summarize_rankings([])
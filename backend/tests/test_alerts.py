"""Tests for turning detector scores into anomaly events."""

from datetime import timezone

import numpy as np
import pytest
from reliantops.alerts import SERVICE_LEVEL, extract_alerts, split_attribution

CASE = "re2tt_ts-auth-service_cpu_1"


def alerts(tau: float = 3.0):
    times = [1000, 1001, 1002, 1003]
    scores = np.array([1.0, 3.0, 5.0, 2.0])
    names = ["a-service_cpu", "a-service_cpu", "b-service", "a-service_mem"]
    return extract_alerts(CASE, "zscore", times, scores, names, tau)


def test_split_attribution() -> None:
    assert split_attribution("ts-auth-service_cpu") == ("ts-auth-service", "cpu")
    assert split_attribution("ts-auth-service_latency-50") == (
        "ts-auth-service",
        "latency-50",
    )
    assert split_attribution("ts-auth-service") == ("ts-auth-service", SERVICE_LEVEL)
    with pytest.raises(ValueError):
        split_attribution("ts_auth_service_cpu")


def test_only_scores_at_or_above_tau_become_alerts() -> None:
    result = alerts()
    assert [a.observed_value for a in result] == [3.0, 5.0]
    assert [(a.service, a.metric_name) for a in result] == [
        ("a-service", "cpu"),
        ("b-service", SERVICE_LEVEL),
    ]


def test_event_fields() -> None:
    first = alerts()[0]
    assert first.timestamp_utc.tzinfo == timezone.utc
    assert int(first.timestamp_utc.timestamp()) == 1001
    assert first.detector == "zscore"
    assert first.severity == "alert"
    assert first.payload_ref == f"{CASE}#t=1001"


def test_event_ids_are_deterministic_and_unique() -> None:
    a, b = alerts(), alerts()
    assert [x.event_id for x in a] == [x.event_id for x in b]
    assert len({x.event_id for x in a}) == len(a)


def test_length_mismatch_raises() -> None:
    with pytest.raises(ValueError):
        extract_alerts(CASE, "zscore", [1, 2], np.array([1.0]), ["a_cpu"], 0.5)
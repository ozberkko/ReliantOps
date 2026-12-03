"""Tests for incident grouping and deduplication."""

import numpy as np
from reliantops.alerts import extract_alerts
from reliantops.incidents import group_alerts, service_evidence

CASE = "re2tt_ts-auth-service_cpu_1"
T0 = 1000


def make(offsets, names, scores=None):
    scores = np.array(scores if scores is not None else [5.0] * len(offsets))
    times = [T0 + o for o in offsets]
    return extract_alerts(CASE, "zscore", times, scores, names, 1.0)


def test_chained_grouping_can_exceed_the_gap() -> None:
    incidents = group_alerts(make([0, 50, 100], ["a_cpu"] * 3))
    assert len(incidents) == 1
    assert (incidents[0].end - incidents[0].start).total_seconds() == 100


def test_gap_boundary() -> None:
    assert len(group_alerts(make([0, 60], ["a_cpu"] * 2))) == 1
    assert len(group_alerts(make([0, 61], ["a_cpu"] * 2))) == 2


def test_same_service_and_metric_are_deduplicated() -> None:
    alerts = make([0, 1, 2], ["a_cpu", "a_cpu", "a_mem"], [2.0, 7.0, 3.0])
    (incident,) = group_alerts(alerts)
    cpu, mem = incident.entries
    assert (cpu.metric_name, cpu.count, cpu.max_score) == ("cpu", 2, 7.0)
    assert (cpu.last_time - cpu.first_time).total_seconds() == 1
    assert (mem.metric_name, mem.count) == ("mem", 1)


def test_services_are_collected_without_implying_a_root_cause() -> None:
    (incident,) = group_alerts(make([0, 10], ["a_cpu", "b_mem"]))
    assert incident.services == frozenset({"a", "b"})


def test_raw_alerts_are_kept_and_first_start_is_earliest_alert() -> None:
    alerts = make([300, 0, 10, 20, 400], ["a_cpu"] * 5)
    incidents = group_alerts(alerts)
    assert incidents[0].start == min(a.timestamp_utc for a in alerts)
    ids = [i for incident in incidents for i in incident.alert_ids]
    assert sorted(map(str, ids)) == sorted(str(a.event_id) for a in alerts)


def test_input_order_does_not_matter_and_empty_is_empty() -> None:
    alerts = make([0, 5, 200, 205], ["a_cpu", "b_cpu", "a_cpu", "b_cpu"])
    assert group_alerts(alerts) == group_alerts(list(reversed(alerts)))
    assert group_alerts([]) == []

def test_service_evidence_is_ordered_by_onset_and_aggregated() -> None:
    alerts = make(
        [0, 5, 10, 12],
        ["b_cpu", "a_cpu", "a_mem", "b_mem"],
        [2.0, 4.0, 9.0, 3.0],
    )
    (incident,) = group_alerts(alerts)
    first, second = service_evidence(incident)
    assert (first.service, first.count, first.max_score) == ("b", 2, 3.0)
    assert first.metrics == ("cpu", "mem")
    assert (second.service, second.count, second.max_score) == ("a", 2, 9.0)
    assert (second.first_time - first.first_time).total_seconds() == 5
    assert (second.last_time - second.first_time).total_seconds() == 5


def test_service_evidence_counts_match_incident_alerts() -> None:
    alerts = make([0, 1, 2, 3], ["a_cpu", "b_mem", "a_mem", "a_cpu"])
    (incident,) = group_alerts(alerts)
    evidence = service_evidence(incident)
    assert sum(ev.count for ev in evidence) == len(incident.alert_ids)
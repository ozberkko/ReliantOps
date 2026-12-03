"""Group alerts into incidents (see docs/research/incident_rule_v1.md)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from reliantops.schemas import AnomalyEvent

GAP_SECONDS = 60  # fixed design decision, not tuned


@dataclass(frozen=True)
class IncidentEntry:
    service: str
    metric_name: str
    first_time: datetime
    last_time: datetime
    count: int
    max_score: float


@dataclass(frozen=True)
class Incident:
    start: datetime
    end: datetime
    entries: tuple[IncidentEntry, ...]
    alert_ids: tuple[UUID, ...]

    @property
    def services(self) -> frozenset[str]:
        return frozenset(entry.service for entry in self.entries)


def _build(alerts: Sequence[AnomalyEvent]) -> Incident:
    merged: dict[tuple[str, str], list] = {}
    for alert in alerts:
        key = (alert.service, alert.metric_name)
        if key not in merged:
            merged[key] = [alert.timestamp_utc, alert.timestamp_utc, 0, 0.0]
        item = merged[key]
        item[1] = alert.timestamp_utc
        item[2] += 1
        item[3] = max(item[3], alert.observed_value)

    entries = tuple(
        IncidentEntry(service, metric, first, last, count, top)
        for (service, metric), (first, last, count, top) in sorted(
            merged.items(), key=lambda kv: (kv[1][0], kv[0])
        )
    )
    return Incident(
        start=alerts[0].timestamp_utc,
        end=alerts[-1].timestamp_utc,
        entries=entries,
        alert_ids=tuple(alert.event_id for alert in alerts),
    )


def group_alerts(
    alerts: Sequence[AnomalyEvent], gap_seconds: int = GAP_SECONDS
) -> list[Incident]:
    """Alerts of ONE case (or one evaluation window) -> incidents.

    The gap is measured between consecutive alerts, so an incident can be
    much longer than gap_seconds. Grouping is temporal only.
    """
    ordered = sorted(alerts, key=lambda a: (a.timestamp_utc, str(a.event_id)))
    incidents: list[Incident] = []
    current: list[AnomalyEvent] = []
    for alert in ordered:
        if current:
            gap = (alert.timestamp_utc - current[-1].timestamp_utc).total_seconds()
            if gap > gap_seconds:
                incidents.append(_build(current))
                current = []
        current.append(alert)
    if current:
        incidents.append(_build(current))
    return incidents

@dataclass(frozen=True)
class ServiceEvidence:
    service: str
    first_time: datetime
    last_time: datetime
    count: int
    max_score: float
    metrics: tuple[str, ...]


def service_evidence(incident: Incident) -> list[ServiceEvidence]:
    """Per-service view of an incident, ordered by first alert time.

    Onset order is not causality; this is evidence for RCA, not a verdict.
    """
    by_service: dict[str, list[IncidentEntry]] = {}
    for entry in incident.entries:
        by_service.setdefault(entry.service, []).append(entry)

    result = [
        ServiceEvidence(
            service,
            min(e.first_time for e in entries),
            max(e.last_time for e in entries),
            sum(e.count for e in entries),
            max(e.max_score for e in entries),
            tuple(sorted({e.metric_name for e in entries})),
        )
        for service, entries in by_service.items()
    ]
    return sorted(result, key=lambda ev: (ev.first_time, ev.service))
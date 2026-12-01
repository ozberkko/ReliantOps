"""Turn detector step scores into canonical anomaly events (alerts)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import NAMESPACE_URL, uuid5

import numpy as np

from reliantops.schemas import AnomalyEvent

SERVICE_LEVEL = "service-level"
ENVIRONMENT = "rcaeval-re2tt"
SEVERITY = "alert"
_NAMESPACE = uuid5(NAMESPACE_URL, "reliantops:alert")


def split_attribution(name: str) -> tuple[str, str]:
    """'ts-auth-service_cpu' -> ('ts-auth-service', 'cpu').

    Assumes service names contain no '_' (true for all 337 RE2-TT columns).
    A name without '_' is a service-level attribution (Isolation Forest v2).
    """
    if name.count("_") > 1:
        raise ValueError(f"ambiguous attribution name: {name!r}")
    service, _, metric = name.partition("_")
    return service, metric or SERVICE_LEVEL


def extract_alerts(
    case: str,
    detector: str,
    times: Sequence[int],
    scores: np.ndarray,
    attribution: Sequence[str],
    tau: float,
) -> list[AnomalyEvent]:
    """One AnomalyEvent per time step with score >= tau."""
    if not len(times) == len(scores) == len(attribution):
        raise ValueError("times, scores and attribution must have equal length")

    alerts = []
    for i in np.flatnonzero(scores >= tau):
        t = int(times[i])
        service, metric = split_attribution(attribution[i])
        alerts.append(
            AnomalyEvent(
                event_id=uuid5(_NAMESPACE, f"{case}|{detector}|{t}"),
                service=service,
                environment=ENVIRONMENT,
                timestamp_utc=datetime.fromtimestamp(t, tz=timezone.utc),
                source=f"detector:{detector}",
                payload_ref=f"{case}#t={t}",
                metric_name=metric,
                observed_value=float(scores[i]),
                severity=SEVERITY,
                detector=detector,
            )
        )
    return alerts
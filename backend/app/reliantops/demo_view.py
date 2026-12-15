"""JSON-ready view of one case for the UI: incidents, RCA ranking, timeline."""

from __future__ import annotations

from collections.abc import Sequence

from reliantops.alerts import extract_alerts
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.evaluation import fault_family
from reliantops.incidents import Incident, group_alerts
from reliantops.rca import rank_candidates, service_table
from reliantops.rca_evaluation import ground_truth_service
from reliantops.series import MetricSeries

TOP = 10
BUCKET = 10  # seconds per timeline point


def _incident_rows(incidents: list[Incident], t0: int, window: str) -> list[dict]:
    return [
        {
            "window": window,
            "start_s": int(incident.start.timestamp()) - t0,
            "end_s": int(incident.end.timestamp()) - t0,
            "alerts": len(incident.alert_ids),
            "services": sorted(incident.services),
            "entries": [
                {
                    "service": entry.service,
                    "metric": entry.metric_name,
                    "first_s": int(entry.first_time.timestamp()) - t0,
                    "last_s": int(entry.last_time.timestamp()) - t0,
                    "count": entry.count,
                    "max_score": round(entry.max_score, 2),
                }
                for entry in incident.entries
            ],
        }
        for incident in incidents
    ]


def case_view(
    name: str,
    series: MetricSeries,
    detector: ZScoreDetector,
    candidates: Sequence[str],
    tau: float,
) -> dict:
    t0 = series.inject_time
    scores = detector.score(series.values)
    attribution = detector.attribute(series.values)

    incidents: list[dict] = []
    for label, window in (("pre", series.pre), ("post", series.post)):
        alerts = extract_alerts(
            name,
            detector.name,
            series.times[window],
            scores[window],
            attribution[window],
            tau,
        )
        incidents += _incident_rows(group_alerts(alerts), t0, label)

    truth = ground_truth_service(name)
    table = service_table(detector, series.values[series.post], candidates)
    evidence = table.max(axis=0)
    ranking = rank_candidates(evidence, candidates)
    score_of = dict(zip(candidates, evidence))

    shown = ranking[:5]
    if truth not in shown:
        shown.append(truth)
    steps = range(0, table.shape[0], BUCKET)
    timeline = {
        "step_s": BUCKET,
        "services": shown,
        "values": [
    [
        round(
            float(table[i : i + BUCKET, candidates.index(s)].max()),
            2,
        )
        for i in steps
    ]
    for s in shown
],
    }
    return {
        "case": name,
        "family": fault_family(name),
        "ground_truth": truth,
        "truth_rank": ranking.index(truth) + 1,
        "inject_time": t0,
        "tau": round(tau, 4),
        "ranking": [
            {
                "rank": position,
                "service": service,
                "score": round(float(score_of[service]), 2),
                "is_truth": service == truth,
            }
            for position, service in enumerate(ranking[:TOP], start=1)
        ],
        "incidents": incidents,
        "timeline": timeline,
    }
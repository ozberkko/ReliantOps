"""Run the incident engine on the validation split (read-only).

Checks the invariants of docs/research/incident_rule_v1.md. Pre- and
post-injection windows are grouped separately. The test split is never loaded.

Usage:  python scripts/run_incidents.py <data folder>
"""

import json
import statistics
import sys
from pathlib import Path

import numpy as np
from reliantops.alerts import extract_alerts
from reliantops.detectors.ewma import EWMADetector
from reliantops.detectors.iforest_service import ServiceIsolationForestDetector
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.evaluation import evaluate_case
from reliantops.incidents import group_alerts
from reliantops.series import load_metric_series


def read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def case_incidents(name, s, detector, tau):
    scores = detector.score(s.values)
    attribution = detector.attribute(s.values)
    outcome = evaluate_case(scores, s.pre, s.post, tau)
    result = {}
    for label, window in (("pre", s.pre), ("post", s.post)):
        alerts = extract_alerts(
            name,
            detector.name,
            s.times[window],
            scores[window],
            attribution[window],
            tau,
        )
        result[label] = (alerts, group_alerts(alerts))
    return outcome, result


def main(root: str) -> None:
    features = read_json("configs/re2tt_features_v1.json")["columns"]
    split = read_json("configs/re2tt_split_v1.json")["split"]
    taus = {
        **read_json("configs/baseline_tau_v1.json")["tau"],
        **read_json("configs/ml_tau_v2.json")["tau"],
    }
    base = Path(root)

    def load(names: list[str]) -> dict:
        return {n: load_metric_series(base / n, features) for n in names}

    calibration = load(split["calibration"])
    validation = load(split["validation"])
    reference = np.vstack([s.values[s.pre] for s in calibration.values()])

    detectors = [
        ZScoreDetector(features),
        EWMADetector(columns=features),
        ServiceIsolationForestDetector(features),
    ]
    for detector in detectors:
        detector.fit(reference)
        tau = taus[detector.name]
        counts = {"pre": [0, 0], "post": [0, 0]}
        durations, services, violations = [], [], 0
        for name, s in validation.items():
            outcome, result = case_incidents(name, s, detector, tau)
            n_alerts, kept = 0, set()
            for label, (alerts, incidents) in result.items():
                counts[label][0] += len(alerts)
                counts[label][1] += len(incidents)
                n_alerts += len(alerts)
                for incident in incidents:
                    kept.update(incident.alert_ids)
                    span = incident.end - incident.start
                    durations.append(span.total_seconds())
                    services.append(len(incident.services))
            post = result["post"][1]
            first = post[0].start.timestamp() - s.inject_time if post else None
            if len(kept) != n_alerts or first != outcome.mttd:
                violations += 1

        alerts_all = counts["pre"][0] + counts["post"][0]
        incidents_all = counts["pre"][1] + counts["post"][1]
        print(f"[{detector.name}] tau={tau:.4f}")
        print(f"    pre : alerts={counts['pre'][0]} incidents={counts['pre'][1]}")
        print(f"    post: alerts={counts['post'][0]} incidents={counts['post'][1]}")
        print(f"    alerts per incident: {alerts_all / max(incidents_all, 1):.1f}")
        print(
            f"    incident duration s: median={statistics.median(durations)} "
            f"max={max(durations)}"
        )
        print(
            f"    services per incident: median={statistics.median(services)} "
            f"max={max(services)}"
        )
        print(f"    invariant violations: {violations} of {len(validation)} cases")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
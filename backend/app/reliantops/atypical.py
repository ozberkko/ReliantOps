"""Structural flags for atypical RE2-TT cases
(docs/research/atypical_case_rule_v1.md)."""

from __future__ import annotations

MIN_SERVICES = 27
MIN_PARENT_RESOLVED = 0.99
MIN_SPANS = 100_000
WINDOW_EDGE = 700


def flag_reasons(row: dict[str, str]) -> list[str]:
    """Reasons for flagging one inventory row; empty if typical."""
    reasons = []
    if int(row["trace_services"]) < MIN_SERVICES:
        reasons.append("few_trace_services")
    if float(row["parent_resolved"]) < MIN_PARENT_RESOLVED:
        reasons.append("partial_parent_links")
    if min(int(row["trace_pre_rows"]), int(row["trace_post_rows"])) < MIN_SPANS:
        reasons.append("low_trace_volume")
    if (
    int(row["trace_first_s"]) > -WINDOW_EDGE
    or int(row["trace_last_s"]) < WINDOW_EDGE
         ):
        reasons.append("trace_window_truncated")
    if not row.get("log_rows"):
        reasons.append("no_logs")
    elif int(row["log_first_s"]) > -WINDOW_EDGE or int(row["log_last_s"]) < WINDOW_EDGE:
        reasons.append("log_window_truncated")
    return reasons
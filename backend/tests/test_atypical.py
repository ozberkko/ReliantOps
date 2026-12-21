"""Tests for the atypical case flags."""

from reliantops.atypical import flag_reasons

TYPICAL = {
    "trace_services": "27", "parent_resolved": "1.0",
    "trace_pre_rows": "400000", "trace_post_rows": "400000",
    "trace_first_s": "-720", "trace_last_s": "719",
    "log_rows": "100000", "log_first_s": "-720", "log_last_s": "720",
}


def test_typical_row_has_no_flags() -> None:
    assert flag_reasons(TYPICAL) == []


def test_each_criterion_is_flagged() -> None:
    cases = {
        "few_trace_services": {"trace_services": "20"},
        "partial_parent_links": {"parent_resolved": "0.9"},
        "low_trace_volume": {"trace_post_rows": "62"},
        "trace_window_truncated": {"trace_last_s": "430"},
        "no_logs": {"log_rows": ""},
        "log_window_truncated": {"log_first_s": "123"},
    }
    for reason, change in cases.items():
        assert flag_reasons({**TYPICAL, **change}) == [reason]


def test_one_or_two_seconds_inside_the_edge_are_not_flagged() -> None:
    row = {**TYPICAL, "trace_first_s": "-718", "trace_last_s": "701"}
    assert flag_reasons(row) == []
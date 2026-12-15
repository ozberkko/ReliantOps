"""Tests for the UI case view."""

import json

import numpy as np
from reliantops.demo_view import case_view
from reliantops.detectors.zscore import ZScoreDetector
from reliantops.series import MetricSeries

COLUMNS = ["a_cpu", "a_mem", "b_cpu", "c_cpu"]
CANDIDATES = ["a", "b", "c"]


def make_case():
    rng = np.random.default_rng(0)
    detector = ZScoreDetector(COLUMNS)
    detector.fit(rng.normal(size=(500, 4)))

    values = rng.normal(size=(30, 4))
    values[12:21, 1] = 40.0  # a_mem deviates in the post window
    series = MetricSeries(
        case="re2tt_a_mem_1",
        times=np.arange(1000, 1030, dtype=np.int64),
        columns=tuple(COLUMNS),
        values=values,
        inject_time=1010,
        pre=slice(0, 10),
        post=slice(10, 30),
    )
    return series, detector


def test_case_view_ranks_incidents_and_timeline() -> None:
    series, detector = make_case()
    view = case_view("re2tt_a_mem_1", series, detector, CANDIDATES, tau=17.0)

    assert view["ground_truth"] == "a"
    assert view["truth_rank"] == 1
    assert view["ranking"][0]["service"] == "a"
    assert view["ranking"][0]["is_truth"] is True

    (incident,) = [i for i in view["incidents"] if i["window"] == "post"]
    assert incident["start_s"] == 2
    assert incident["end_s"] == 10
    assert incident["services"] == ["a"]
    assert incident["alerts"] == 9
    assert not [i for i in view["incidents"] if i["window"] == "pre"]

    timeline = view["timeline"]
    assert timeline["services"][0] == "a"
    assert len(timeline["values"][0]) == 2  # 20 rows in 10 s buckets
    assert max(timeline["values"][0]) > 17


def test_view_is_json_serializable() -> None:
    series, detector = make_case()
    view = case_view("re2tt_a_mem_1", series, detector, CANDIDATES, tau=17.0)
    assert json.loads(json.dumps(view)) == view
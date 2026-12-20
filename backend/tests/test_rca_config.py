"""The frozen RCA configuration must match the code."""

import json
from pathlib import Path

from reliantops.graph import load_graph
from reliantops.rca import METHODS, RRF_K, SEED_SIZE
from reliantops.windows import POST_SECONDS

ROOT = Path(__file__).resolve().parents[2]


def read(name: str) -> dict:
    return json.loads((ROOT / "configs" / name).read_text(encoding="utf-8"))


def test_frozen_rca_config_matches_the_code() -> None:
    config = read("rca_v1.json")
    assert config["fusion"]["k"] == RRF_K
    assert config["graph"]["seed_size"] == SEED_SIZE
    assert tuple(config["methods"]) == METHODS
    assert config["window_seconds"] == POST_SECONDS
    assert len(load_graph(ROOT / config["graph"]["file"]).nodes) == 27
    columns = read("re2tt_features_v1.json")["columns"]
    assert config["candidates"] == len({c.split("_", 1)[0] for c in columns})
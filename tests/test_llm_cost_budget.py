import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from aivideo import llm


def _write_job_cost_log(path):
    llm.set_cost_log(str(path))
    llm._log_cost("plan", "test-model", 1, 1, .01, .25)
    return json.loads(path.read_text(encoding="utf-8"))


def test_cost_logs_are_isolated_between_worker_contexts(tmp_path):
    paths = [tmp_path / "a.json", tmp_path / "b.json"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        logs = list(pool.map(_write_job_cost_log, paths))
    assert [log[0]["total_usd"] for log in logs] == [.25, .25]
    assert all(len(log) == 1 for log in logs)


def test_job_cost_limit_stops_after_the_call_that_crosses_it(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "_max_cost", lambda: .5)
    llm.set_cost_log(str(tmp_path / "cost.json"))
    llm._log_cost("first", "test-model", 1, 1, .01, .25)
    with pytest.raises(RuntimeError, match="stopping further hosted calls"):
        llm._log_cost("second", "test-model", 1, 1, .01, .30)
    rows = json.loads((tmp_path / "cost.json").read_text(encoding="utf-8"))
    assert rows[-1]["total_usd"] == .55


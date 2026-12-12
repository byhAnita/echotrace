"""crawl_all.cmd_run: the retry loop around run_once (docs/crawl-all.md, C7)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "phase0" / "crawl_all.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("crawl_all", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["crawl_all"] = mod  # dataclasses look their module up here
    spec.loader.exec_module(mod)
    return mod


def drive(
    monkeypatch: pytest.MonkeyPatch, results: list[object], cap: int = 4000
) -> tuple[int, list[int], list[int]]:
    """cmd_run over scripted run_once results: (exit code, sleeps, budgets passed)."""
    mod = load()
    queue = [r if isinstance(r, int) else mod.Retry(*r) for r in results]  # type: ignore[misc]
    sleeps: list[int] = []
    budgets: list[int] = []

    def run_once(data: Path, tier: int, budget: int) -> object:
        budgets.append(budget)
        return queue.pop(0)

    monkeypatch.setattr(mod, "run_once", run_once)
    monkeypatch.setattr(mod.time, "sleep", sleeps.append)
    code = mod.cmd_run(Path("unused"), 2, cap)
    assert not queue, "cmd_run stopped before using every scripted result"
    return code, sleeps, budgets


def test_a_retried_request_waits_longer_each_time_then_goes_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    code, sleeps, budgets = drive(
        monkeypatch, [("pb_1_pn766.bin", 1989002, 700), ("pb_1_pn766.bin", 1989002, 1), 0]
    )
    assert code == 0
    assert sleeps == [300, 900]
    assert budgets == [4000, 3300, 3299]  # the chunk cap holds across runs


def test_the_fourth_failure_in_a_row_of_one_request_stops(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    same = ("pb_1_pn766.bin", 1989002, 1)
    code, sleeps, _ = drive(monkeypatch, [same, same, same, same])
    assert code == 3
    assert sleeps == [300, 900, 2700]


def test_a_failure_of_another_request_starts_the_waits_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    code, sleeps, _ = drive(
        monkeypatch,
        [("pb_1_pn766.bin", 1989002, 5), ("pb_1_pn900.bin", 1989002, 5), 3],
    )
    assert code == 3  # a refusal from run_once is passed on unchanged
    assert sleeps == [300, 300]


def test_no_new_run_once_the_chunk_cap_is_spent(monkeypatch: pytest.MonkeyPatch) -> None:
    code, sleeps, _ = drive(monkeypatch, [("pb_1_pn5.bin", 1989002, 10)], cap=10)
    assert code == 0
    assert sleeps == []

import types
import pytest


@pytest.fixture
def fake_clock(monkeypatch: pytest.MonkeyPatch) -> types.SimpleNamespace:
    """A controllable fake clock that replaces time.perf_counter in the Stopwatch module.

    Usage in tests:
        fake_clock.advance(0.01)  # advance 10 ms
        now = fake_clock.now()    # current fake time
    """
    t = {"value": 0.0}

    def now() -> float:
        return t["value"]

    def advance(dt: float) -> None:
        t["value"] += float(dt)

    clock = types.SimpleNamespace(now=now, advance=advance)
    # Patch the perf_counter used by Stopwatch implementation
    # Module is installed as package name "stopwatch"
    monkeypatch.setattr("stopwatch.stopwatch.time.perf_counter", clock.now)
    return clock

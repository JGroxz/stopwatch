import logging
import types
import pytest

from stopwatch import Stopwatch

log = logging.getLogger(__name__)


def test_context_behavior(fake_clock: types.SimpleNamespace) -> None:
    """
    Tests if the time measurements are correct when starting and stopping the stopwatch.
    
    Args:
        fake_clock: Controllable fake clock fixture.
    """

    TEST_TIME = 0.01

    with Stopwatch() as sw:
        assert sw.elapsed < TEST_TIME, (
            f"Stopwatch measured more time than expected before the delay "
            f"(read value: {sw.elapsed:.3f} s, expected less than {TEST_TIME:.3f} s)."
        )

        fake_clock.advance(TEST_TIME)

        assert sw.elapsed >= TEST_TIME, (
            f"Stopwatch did not measure the correct time inside the context "
            f"(measured {sw.elapsed:.3f} s, expected at least {TEST_TIME:.3f} s)."
        )

    assert sw.elapsed >= TEST_TIME, (
        f"Stopwatch did not measure the correct time outside the context "
        f"(measured {sw.elapsed:.3f} s, expected at least {TEST_TIME:.3f} s)."
    )
    last_elapsed_time = sw.elapsed

    fake_clock.advance(TEST_TIME)

    assert sw.elapsed == last_elapsed_time, (
        f"Elapsed time must not change after the context has been left "
        f"(measured {sw.elapsed:.3f} s, expected {last_elapsed_time:.3f} s)."
    )


def test_elapsed(fake_clock: types.SimpleNamespace) -> None:
    """
    Tests that elapsed time in seconds and milliseconds are consistent.
    
    Args:
        fake_clock: Controllable fake clock fixture.
    """

    TEST_TIME = 0.02

    with Stopwatch() as sw:
        fake_clock.advance(TEST_TIME)

        elapsed_s = sw.elapsed
        elapsed_ms = sw.elapsed_ms

        assert abs((elapsed_s * 1000) - elapsed_ms) < 1e-6, (
            f"Elapsed time in seconds and milliseconds are inconsistent "
            f"(elapsed: {elapsed_s:.6f} s vs {elapsed_ms:.3f} ms)."
        )


@pytest.mark.parametrize(
    "advance,present,absent,desc",
    [
        (0.00001, (" \u00b5s",), (" ms", " s", " min", " h"), "~10 µs -> only µs"),
        (0.0001,  (" \u00b5s",), (" ms", " s", " min", " h"), "+100 µs -> only µs"),
        (0.005,   (" ms", " \u00b5s"), (" s", " min", " h"), "+5 ms -> ms+µs"),
        (0.01,    (" ms",), (" \u00b5s", " s", " min", " h"), "+10 ms -> ms only"),
        (0.1,     (" ms",), (" \u00b5s", " s", " min", " h"), "+100 ms -> ms only"),
        (1.0,     (" s",),  (" ms", " \u00b5s", " min", " h"), "+1 s -> seconds"),
        (64.0,    (" min", " s"), (" ms", " \u00b5s", " h"),   "+64 s -> minutes"),
        (7319.0,  (" h", " min", " s"), (" ms", " \u00b5s"),    "+7319 s -> hours"),
    ],
)
def test_elapsed_pretty(
    capsys: pytest.CaptureFixture[str],
    fake_clock: types.SimpleNamespace,
    advance: float,
    present: tuple[str, ...],
    absent: tuple[str, ...],
    desc: str,
) -> None:
    """
    Tests that the pretty-printed elapsed time contains the expected units.
    
    Args:
        capsys: pytest fixture to capture printed output.
        fake_clock: Controllable fake clock fixture.
        advance: Time to advance the fake clock by.
        present: Tuple of strings that should be present in the output.
        absent: Tuple of strings that should be absent in the output.
        desc: Description of the test case.
    """

    def capture_parts(capsys: pytest.CaptureFixture[str]) -> str:
        out = capsys.readouterr().out.strip()
        left, right = out.split(" / ")
        assert right == "Stopwatch()"
        return left
    
    
    def assert_state(left: str, running: bool) -> None:
        assert ("(running)" in left) if running else ("(stopped)" in left)
    
    
    def assert_units(left: str, present: tuple[str, ...] = (), absent: tuple[str, ...] = ()) -> None:
        for token in present:
            assert token in left, f"expected '{token}' in: {left}"
        for token in absent:
            assert token not in left, f"did not expect '{token}' in: {left}"
            
    def print_times(stopwatch: Stopwatch) -> None:
        print(f"{stopwatch} / {stopwatch!r}")

    with Stopwatch() as sw:
        fake_clock.advance(advance)
        print_times(sw)
        left = capture_parts(capsys)
        assert_state(left, running=True)
        assert_units(left, present=present, absent=absent)

    # After the context: state should be (stopped)
    print(f"After context: {sw} / {sw!r}")
    left = capture_parts(capsys)
    assert_state(left, running=False)


def test_exception_propagation(fake_clock: types.SimpleNamespace) -> None:
    """
    Tests that exceptions raised within the stopwatch context are propagated correctly.
    
    Args:
        fake_clock: Controllable fake clock fixture.
    """

    class CustomError(Exception):
        pass

    message = "This is a test exception."

    try:
        with Stopwatch():
            fake_clock.advance(0.01)
            raise CustomError(message)
    except CustomError as e:
        assert str(e) == message, (
            f"Exception message mismatch (got: {str(e)})."
        )
    else:
        assert False, "CustomError was not propagated from within the Stopwatch context."

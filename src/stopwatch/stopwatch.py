from __future__ import annotations

import contextlib
import time
from types import TracebackType


class Stopwatch(contextlib.AbstractContextManager):
    """
    A context manager that measures the time elapsed between its creation and its exit.
    """

    _start_time: float
    """Moment in time when the stopwatch was started."""
    _duration: float | None = None
    """Duration between start and exit. None if the stopwatch is still running."""

    def __enter__(self) -> Stopwatch:
        self._duration = None
        self._start_time = time.perf_counter()

        return self

    def __exit__(
        self,
        __exc_type: type[BaseException] | None,
        __exc_value: BaseException | None,
        __traceback: TracebackType | None,
    ) -> bool | None:
        self._duration = time.perf_counter() - self._start_time

        if __exc_value is not None:
            raise __exc_value

        return None

    def __str__(self) -> str:
        state = "running" if (self._duration is None) else "stopped"
        return f"⏱ {self.elapsed_pretty} ({state})"

    def __repr__(self) -> str:
        return "Stopwatch()"

    @property
    def elapsed(self) -> float:
        """
        Returns the elapsed time in seconds.

        Notes:
            If inside the context, returns the time elapsed since its creation.
            If the context has already exited, returns the time elapsed between its creation and exit.
        """
        if self._duration is None:
            return time.perf_counter() - self._start_time
        else:
            return self._duration

    @property
    def elapsed_ms(self) -> float:
        """
        Returns the elapsed time in milliseconds.

        Notes:
            If inside the context, returns the time elapsed since its creation.
            If the context has already exited, returns the time elapsed between its creation and exit.
        """
        return self.elapsed * 1000

    @property
    def elapsed_pretty(self) -> str:
        """
        Returns the elapsed time as a pretty string.

        Notes:
            If inside the context, returns the time elapsed since its creation.
            If the context has already exited, returns the time elapsed between its creation and exit.
        """
        seconds_raw = self.elapsed

        hours = int(seconds_raw // 3600)
        minutes = int((seconds_raw % 3600) // 60)
        seconds = seconds_raw % 60
        milliseconds = (seconds_raw * 1000) % 1000
        microseconds = (seconds_raw * 1_000_000) % 1000

        if hours >= 1:
            return f"{hours:.0f} h {minutes:.0f} min {seconds:.0f} s"
        elif minutes >= 1:
            return f"{minutes:.0f} min {seconds:.0f} s"
        elif seconds >= 1:
            return f"{seconds:.1f} s"
        elif milliseconds >= 10:
            return f"{milliseconds:.0f} ms"
        elif milliseconds >= 1:
            return f"{milliseconds:.0f} ms {microseconds:.0f} µs"
        else:
            return f"{microseconds:.0f} µs"

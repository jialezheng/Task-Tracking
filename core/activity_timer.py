"""
core/activity_timer.py — Live timer logic for an active tracking session.

Runs elapsed-time counting in a background thread.
The UI polls get_elapsed() every second via self.after().

Usage:
    timer = ActivityTimer()
    timer.start()
    timer.pause()
    timer.resume()
    result = timer.stop()   # returns dict with start, end, minutes
"""

import threading
import time
from datetime import datetime


class ActivityTimer:
    def __init__(self):
        self._start_time: datetime | None = None
        self._pause_time: datetime | None = None
        self._paused_seconds: float = 0.0
        self._running = False
        self._paused = False
        self._lock = threading.Lock()

    # ── Controls ───────────────────────────────────────────────────────────

    def start(self):
        with self._lock:
            self._start_time    = datetime.now()
            self._paused_seconds = 0.0
            self._running       = True
            self._paused        = False

    def pause(self):
        with self._lock:
            if self._running and not self._paused:
                self._pause_time = datetime.now()
                self._paused     = True

    def resume(self):
        with self._lock:
            if self._paused and self._pause_time:
                self._paused_seconds += (
                    datetime.now() - self._pause_time
                ).total_seconds()
                self._pause_time = None
                self._paused     = False

    def stop(self) -> dict:
        """
        Stop the timer and return a session summary dict.
        Returns start/end as HH:MM strings and minutes as int.
        """
        with self._lock:
            end_time = datetime.now()
            self._running = False

            if self._paused and self._pause_time:
                self._paused_seconds += (
                    end_time - self._pause_time
                ).total_seconds()

            raw_seconds = (
                end_time - self._start_time
            ).total_seconds() - self._paused_seconds

            minutes = max(1, int(raw_seconds / 60))  # minimum 1 minute

            return {
                "start":   self._start_time.strftime("%H:%M"),
                "end":     end_time.strftime("%H:%M"),
                "minutes": minutes,
            }

    # ── Queries ────────────────────────────────────────────────────────────

    def get_elapsed(self) -> tuple[int, int, int]:
        """
        Return (hours, minutes, seconds) of active time so far.
        Excludes paused duration.
        """
        with self._lock:
            if not self._running or self._start_time is None:
                return (0, 0, 0)

            now = self._pause_time if self._paused else datetime.now()
            raw = (now - self._start_time).total_seconds() - self._paused_seconds
            raw = max(0, raw)

            h = int(raw // 3600)
            m = int((raw % 3600) // 60)
            s = int(raw % 60)
            return (h, m, s)

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def is_paused(self) -> bool:
        return self._paused

    @property
    def start_time(self) -> datetime | None:
        return self._start_time
import logging
import os
from threading import Thread, Event

from .scheduler import run_due_checks

logger = logging.getLogger(__name__)


def bounded_integer(name, default, minimum, maximum):
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        value = default

    return min(maximum, max(minimum, value))


class MonitoringWorker:

    def __init__(self):
        self.enabled = (
            os.getenv(
                "MONITORING_ENABLED",
                "false"
            ).lower() == "true"
        )

        self.interval_seconds = bounded_integer(
            "MONITORING_INTERVAL_SECONDS",
            120, 60, 86400
        )

        self.poll_seconds = bounded_integer(
            "MONITORING_POLL_SECONDS",
            15, 5, 300
        )

        self.stop_event = Event()
        self.thread = None
        self.last_cycle_count = 0

    def start(self):
        if not self.enabled:
            return

        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()

        self.thread = Thread(
            target=self.run,
            name="pulsestack-monitor",
            daemon=True
        )

        self.thread.start()

        logger.info("Monitoring worker started")

    def stop(self):
        self.stop_event.set()

        if self.thread:
            self.thread.join(timeout=15)

    def run(self):
        while not self.stop_event.is_set():
            try:
                self.last_cycle_count = run_due_checks(
                    interval_seconds=self.interval_seconds,
                    stop_event=self.stop_event
                )

            except Exception:
                logger.exception(
                    "Monitoring cycle encountered an error"
                )

            self.stop_event.wait(self.poll_seconds)

    def status(self):
        return {
            "enabled": self.enabled,
            "running": bool(
                self.thread and self.thread.is_alive()
            ),
            "interval_seconds": self.interval_seconds,
            "poll_seconds": self.poll_seconds,
            "last_cycle_count": self.last_cycle_count
        }

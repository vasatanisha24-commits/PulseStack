from app.worker import MonitoringWorker, bounded_integer


def test_monitoring_disabled_by_default(monkeypatch):
    monkeypatch.delenv(
        "MONITORING_ENABLED",
        raising=False
    )

    worker = MonitoringWorker()

    assert worker.enabled is False
    assert worker.status()["running"] is False


def test_worker_configuration(monkeypatch):
    monkeypatch.setenv("MONITORING_ENABLED", "true")
    monkeypatch.setenv(
        "MONITORING_INTERVAL_SECONDS",
        "180"
    )

    worker = MonitoringWorker()

    assert worker.enabled is True
    assert worker.interval_seconds == 180


def test_worker_enforces_minimum_interval(monkeypatch):
    monkeypatch.setenv(
        "MONITORING_INTERVAL_SECONDS",
        "1"
    )

    worker = MonitoringWorker()

    assert worker.interval_seconds == 60


def test_invalid_configuration_uses_default(monkeypatch):
    monkeypatch.setenv("TEST_INTERVAL", "invalid")

    assert bounded_integer(
        "TEST_INTERVAL", 120, 60, 3600
    ) == 120

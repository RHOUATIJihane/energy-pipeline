from datetime import UTC, datetime

import pandas as pd

from energy_pipeline.monitoring import completeness, failed_checks, freshness


def hourly(start: str, hours: int) -> pd.DataFrame:
    return pd.DataFrame({"timestamp": pd.date_range(start, periods=hours, freq="1h", tz="UTC")})


def test_freshness_ok_when_recent():
    table = hourly("2026-01-01", 24)  # last row: 1 January, 23:00
    result = freshness(table, now=datetime(2026, 1, 2, 11, 0, tzinfo=UTC))
    assert result["age_hours"] == 12.0
    assert result["ok"]


def test_freshness_fails_when_last_row_is_nine_days_old():
    table = hourly("2026-01-01", 24)
    result = freshness(table, now=datetime(2026, 1, 10, 23, 0, tzinfo=UTC))
    assert result["age_hours"] == 216.0
    assert not result["ok"]


def test_completeness_counts_48_missing_hours():
    table = hourly("2026-01-01", 40 * 24)
    gap = (table["timestamp"] >= pd.Timestamp("2026-02-04", tz="UTC")) & (
        table["timestamp"] < pd.Timestamp("2026-02-06", tz="UTC")
    )
    result = completeness(table[~gap])
    assert result["missing_hours"] == 48
    assert not result["ok"]


def test_failed_checks_one_message_when_only_freshness_fails():
    summary = {
        "freshness": {"ok": False, "age_hours": 216.0},
        "completeness": {"ok": True, "missing_hours": 0},
    }
    assert len(failed_checks(summary)) == 1


def test_failed_checks_ignores_drift():
    summary = {
        "freshness": {"ok": True, "age_hours": 1.0},
        "completeness": {"ok": True, "missing_hours": 0},
        "drift": {"temperature_c": {"score": 0.4, "threshold": 0.1, "drifted": True}},
    }
    assert failed_checks(summary) == []

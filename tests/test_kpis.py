import datetime

import pandas as pd
import pytest

from energy_pipeline.kpis import daily_summary, thermosensitivity, weekend_to_weekday_ratio


def hourly_day(day: str, consumption: list[float], temperature: float = 10.0) -> pd.DataFrame:
    """24 hours of one local (Paris) day, given as 24 consumption values."""
    local = pd.date_range(day, periods=24, freq="1h", tz="Europe/Paris")
    return pd.DataFrame(
        {
            "timestamp": local.tz_convert("UTC"),
            "consumption_mw": consumption,
            "solar_mw": 100.0,
            "wind_mw": 50.0,
            "hydro_mw": 350.0,
            "thermal_mw": 0.0,
            "temperature_c": temperature,
            "wind_kmh": 10.0,
            "humidity_pct": 60.0,
        }
    )


def test_daily_summary_peak_energy_and_share():
    consumption = [2000.0] * 24
    consumption[19] = 4000.0  # peak at 19:00 local time
    daily = daily_summary(hourly_day("2025-01-15", consumption))

    assert len(daily) == 1
    row = daily.iloc[0]
    assert row["peak_mw"] == 4000.0
    assert row["peak_hour"] == 19
    assert row["energy_gwh"] == pytest.approx(50.0)  # 23 * 2000 + 4000 MWh
    assert row["renewable_share"] == pytest.approx(24 * 500 / 50_000)


def test_summer_day_gives_one_row_dated_1_july():
    daily = daily_summary(hourly_day("2025-07-01", [2000.0] * 24))
    assert len(daily) == 1
    assert daily.iloc[0]["date"] == datetime.date(2025, 7, 1)


def test_day_with_only_5_hours_is_dropped():
    five_hours = hourly_day("2025-01-15", [2000.0] * 24).head(5)
    assert len(daily_summary(five_hours)) == 0


def test_thermosensitivity_ignores_days_above_the_threshold():
    daily = pd.DataFrame(
        {
            "mean_temperature_c": [0.0, 5.0, 10.0, 25.0],
            "mean_mw": [5000.0, 4500.0, 4000.0, 9999.0],
        }
    )
    # The 25 degree day is above the 15 degree threshold, so it is not used in the fit.
    assert thermosensitivity(daily) == pytest.approx(100.0)


def test_weekend_to_weekday_ratio():
    # Monday 6 January 2025 to Sunday 12 January 2025
    daily = pd.DataFrame(
        {
            "date": pd.date_range("2025-01-06", periods=7).date,
            "mean_mw": [4000.0] * 5 + [3000.0] * 2,
        }
    )
    assert weekend_to_weekday_ratio(daily) == pytest.approx(0.75)


def test_weekend_to_weekday_ratio_is_nan_without_weekend():
    daily = pd.DataFrame(
        {"date": pd.date_range("2025-01-06", periods=3).date, "mean_mw": [4000.0] * 3}
    )
    assert pd.isna(weekend_to_weekday_ratio(daily))

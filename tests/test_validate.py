import pandas as pd
import pandera.errors
import pytest

from energy_pipeline.validate import validate_hourly


def small_hourly_table(consumption=(3000.0, 3100.0)):
    return pd.DataFrame(
        {
            "timestamp": pd.date_range("2025-01-01", periods=len(consumption), freq="1h", tz="UTC"),
            "consumption_mw": list(consumption),
            "solar_mw": 10.0,
            "wind_mw": 5.0,
            "hydro_mw": 100.0,
            "thermal_mw": 20.0,
            "temperature_c": 12.0,
            "wind_kmh": 15.0,
            "humidity_pct": 60.0,
        }
    )


def test_validate_hourly_accepts_a_correct_table():
    table = small_hourly_table()
    assert len(validate_hourly(table)) == 2


def test_validate_hourly_rejects_negative_consumption():
    table = small_hourly_table(consumption=(3000.0, -40.0))
    with pytest.raises(pandera.errors.SchemaErrors):
        validate_hourly(table)


def test_validate_hourly_rejects_an_unknown_column():
    table = small_hourly_table()
    table["surprise"] = 1
    with pytest.raises(pandera.errors.SchemaErrors):
        validate_hourly(table)

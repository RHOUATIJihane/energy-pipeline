import datetime

import pandas as pd
import pytest

from energy_pipeline import features


def invented_daily_table() -> pd.DataFrame:
    """30 days from 1 January 2025; consumption rises by 10 MW per day from 3000."""
    return pd.DataFrame(
        {
            "date": pd.date_range("2025-01-01", periods=30).date,
            "mean_mw": [3000.0 + 10 * day for day in range(30)],
            "mean_temperature_c": 8.0,
        }
    )


def test_first_row_and_lags():
    table = features.build_daily_features(invented_daily_table())
    first = table.iloc[0]
    assert first["date"] == datetime.date(2025, 1, 8)
    assert first["mean_mw_lag1"] == 3060.0  # value of 7 January
    assert first["mean_mw_lag7"] == 3000.0  # value of 1 January


def test_time_split_puts_the_past_in_train():
    table = features.build_daily_features(invented_daily_table())
    train, test = features.time_split(table, test_days=5)
    assert train["date"].max() < test["date"].min()
    assert len(test) == 5


def test_make_target_refuses_a_test_period_with_one_class():
    table = features.build_daily_features(invented_daily_table())
    train, test = features.time_split(table, test_days=5)
    # consumption only rises, so every test day is above the threshold of the train period
    with pytest.raises(ValueError, match="only one class"):
        features.make_target(train, test)

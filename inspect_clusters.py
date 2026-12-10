import joblib
import pandas as pd
from pathlib import Path
from energy_pipeline import features, kpis

hourly = pd.read_parquet("data/processed/energy_hourly.parquet")
daily = kpis.daily_summary(hourly)
profiles = features.daily_profiles(hourly)

model = joblib.load("models/daily-profile-clusters.joblib")
labels = model.predict(profiles)

stats = pd.DataFrame({
    "date": pd.to_datetime(profiles.index),
    "cluster": labels
})

stats["weekday"] = stats["date"].dt.dayofweek
stats["month"] = stats["date"].dt.month

stats = stats.merge(
    daily[["date", "mean_temperature_c"]],
    left_on=stats["date"].dt.date,
    right_on="date",
    how="left"
)

print(
    stats.groupby("cluster").agg(
        days=("date_x", "count"),
        weekend_share=("weekday", lambda x: (x >= 5).mean()),
        mean_month=("month", "mean"),
        mean_temperature=("mean_temperature_c", "mean")
    ).round(3).to_string()
)

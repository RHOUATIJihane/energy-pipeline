import mlflow
from energy_pipeline.train import TRACKING_URI

mlflow.set_tracking_uri(TRACKING_URI)

experiment = mlflow.get_experiment_by_name("daily-profiles")

if experiment is None:
    print("Experiance daily-profiles introuvable")
else:
    runs = mlflow.search_runs(
        experiment_ids=[experiment.experiment_id]
    )
    columns = [
        "params.model",
        "params.n_clusters",
        "metrics.silhouette",
        "metrics.stability_ari",
        "metrics.smallest_cluster_days",
        "run_id",
    ]
    print(
        runs[columns]
        .sort_values("metrics.silhouette", ascending=False)
        .to_string(index=False)
    )

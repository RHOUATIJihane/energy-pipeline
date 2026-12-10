import mlflow
from energy_pipeline.train import TRACKING_URI, CLUSTERING_NAME

mlflow.set_tracking_uri(TRACKING_URI)

run_id = "2b47c671b7704a76aacf54a41bcb0c0f"

version = mlflow.register_model(
    f"runs:/{run_id}/model",
    CLUSTERING_NAME
)

print(f"Modèle enregistré : {CLUSTERING_NAME}, version {version.version}")

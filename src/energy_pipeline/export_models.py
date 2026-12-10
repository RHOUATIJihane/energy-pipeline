
"""
Copy the registered models from MLflow into the models/ folder
for the deployed application.

The online application cannot access the MLflow database on your laptop.
It therefore reads two small files committed to Git:
- The exported model (.joblib)
- A JSON card containing the model's metadata and origin.

Run:
    python -m energy_pipeline.export_models
"""

import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import joblib
import mlflow

from energy_pipeline.config import PROJECT_ROOT
from energy_pipeline.train import (
    CLASSIFIER_NAME,
    CLUSTERING_NAME,
    TRACKING_URI,
)


logger = logging.getLogger("energy_pipeline")

MODELS_DIR = PROJECT_ROOT / "models"


def export(name: str, models_dir: Path = MODELS_DIR) -> Path:
    """
    Save the latest registered version of a model as
    models/<name>.joblib, along with a JSON metadata card.
    """

    client = mlflow.MlflowClient()

    # Retrieve the latest registered model version
    version = max(
        client.search_model_versions(f"name='{name}'"),
        key=lambda v: int(v.version),
    )

    # Retrieve the MLflow run associated with this model version
    run = client.get_run(version.run_id)

    # Load the model from the MLflow Model Registry
    model = mlflow.sklearn.load_model(
        f"models:/{name}/{version.version}"
    )

    # Create the destination directory if it does not exist
    models_dir.mkdir(parents=True, exist_ok=True)

    # Export the model as a Joblib file
    model_path = models_dir / f"{name}.joblib"
    joblib.dump(model, model_path)

    # Build the model metadata card
    card = {
        "name": name,
        "version": int(version.version),
        "run_id": version.run_id,
        "exported_at": datetime.now(UTC).isoformat(
            timespec="seconds"
        ),
        "params": dict(run.data.params),
        "metrics": {
            key: round(value, 4)
            for key, value in run.data.metrics.items()
        },
    }

    # Save the metadata card as a JSON file
    card_path = models_dir / f"{name}.json"
    card_path.write_text(
        json.dumps(card, indent=2),
        encoding="utf-8",
    )

    logger.info(
        "Exported %s version %s to %s",
        name,
        version.version,
        model_path,
    )

    return model_path


def main() -> None:
    """Export the latest versions of the registered models."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    # Configure the MLflow tracking server
    mlflow.set_tracking_uri(TRACKING_URI)

    # Export both registered models
    for name in (CLASSIFIER_NAME, CLUSTERING_NAME):
        export(name)


if __name__ == "__main__":
    main()

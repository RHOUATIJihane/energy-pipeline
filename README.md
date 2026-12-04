# energy-pipeline

Dépôt GitHub : https://github.com/RHOUATIJihane/energy-pipeline

Ce projet nettoie les données de consommation et de production d'électricité de la région Provence-Alpes-Côte d'Azur (PACA), puis les associe à la météo de Marseille pour obtenir une seule table, avec une ligne par heure.

C'est mon travail pour le TP1 . Les réponses aux questions du TP sont dans le fichier `REPONSES_TP1.md`.

## Les données

Les deux fichiers sont dans `data/frozen/`. C'est une copie figée, pour que les résultats restent les mêmes à chaque fois.

- `consumption_paca.csv` : consommation et production d'électricité en PACA, toutes les 15 ou 30 minutes depuis novembre 2024, en MW. Le séparateur est `;`. Source : ODRÉ, données ouvertes éCO2mix régional.
- `weather_marseille.csv` : température, vitesse du vent et humidité à Marseille, heure par heure. Le séparateur est `,`. Source : Open-Meteo.

## Installation

Il faut Python 3.11 ou plus récent. Le projet utilise Python 3.12.

Avec uv :

```bash
git clone https://github.com/RHOUATIJihane/energy-pipeline.git
cd energy-pipeline
uv sync
```

`uv sync` crée le dossier `.venv` et installe les versions exactes notées dans `uv.lock`, y compris les outils de développement (pytest, ruff, jupyterlab). Ensuite, on met `uv run` devant chaque commande.

Avec conda :

```bash
git clone https://github.com/RHOUATIJihane/energy-pipeline.git
cd energy-pipeline
conda create -n mlops python=3.12
conda activate mlops
pip install -e . --group dev
```

Avec conda, on active l'environnement et on enlève simplement `uv run` des commandes.

## Utilisation

Depuis la racine du projet, ce petit script construit la table finale :

```bash
uv run python -c "
import pandas as pd
from energy_pipeline.config import load_config
from energy_pipeline.transform import build_hourly_table, clean_consumption, clean_weather

config = load_config()
conso = pd.read_csv(config.data_dir / 'frozen' / 'consumption_paca.csv', sep=';')
meteo = pd.read_csv(config.data_dir / 'frozen' / 'weather_marseille.csv')

table = build_hourly_table(clean_consumption(conso), clean_weather(meteo))
print(table.shape)
print(table.head())
"
```

Le résultat attendu pour la forme de la table est `(18190, 9)`.

Les réglages (dossier des données, code de la région, coordonnées de Marseille) sont dans `config.toml`. On peut changer le dossier des données avec la variable d'environnement `DATA_DIR`, qui est prioritaire sur le fichier.

## Tests et qualité du code

```bash
uv run pytest
uv run ruff check
uv run ruff format
```

`pytest` doit afficher `4 passed` et `ruff check` doit afficher `All checks passed!`.

## Organisation du projet

- `pyproject.toml` : les dépendances, les outils de développement, la version de Python et les réglages de ruff
- `uv.lock` : les versions exactes installées
- `config.toml` : les réglages du projet
- `src/energy_pipeline/config.py` : lit `config.toml` et la variable `DATA_DIR`
- `src/energy_pipeline/transform.py` : les fonctions `clean_consumption`, `clean_weather` et `build_hourly_table`
- `tests/test_transform.py` : les tests automatiques
- `notebooks/messy_notebook.ipynb` : l'ancien notebook, gardé comme archive
- `data/frozen/` : les données figées
- `REPONSES_TP1.md` : mes réponses aux questions du TP

## Colonnes de la table finale

La table a une ligne par heure UTC et 9 colonnes, triées par date. Seules les heures présentes dans les deux sources sont gardées.

- `timestamp` : début de l'heure, en UTC
- `consumption_mw` : consommation moyenne d'électricité en PACA sur l'heure, en MW
- `solar_mw` : production solaire moyenne sur l'heure, en MW
- `wind_mw` : production éolienne moyenne sur l'heure, en MW
- `hydro_mw` : production hydraulique moyenne sur l'heure, en MW
- `thermal_mw` : production thermique moyenne sur l'heure, en MW
- `temperature_c` : température de l'air à 2 m à Marseille, en °C
- `wind_kmh` : vitesse du vent à 10 m à Marseille, en km/h
- `humidity_pct` : humidité relative à 2 m à Marseille, en %

Quand un même horaire apparaît plusieurs fois dans le fichier de consommation, on garde la version la plus révisée : d'abord « Données définitives », puis « Données consolidées », puis « Données temps réel ».

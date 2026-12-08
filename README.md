# energy-pipeline

![tests](https://github.com/RHOUATIJihane/energy-pipeline/actions/workflows/tests.yml/badge.svg)

Dépôt GitHub : https://github.com/RHOUATIJihane/energy-pipeline/tree/tp2

Ce projet nettoie les données de consommation et de production d'électricité de la région Provence-Alpes-Côte d'Azur (PACA), puis les associe à la météo de Marseille pour obtenir une seule table, avec une ligne par heure.

C'est mon travail pour les TP1 et TP2 du cours Processus Data (M2 SID, Aix-Marseille Université). Les réponses aux questions sont dans les fichiers `REPONSES_TP1.md` et `REPONSES_TP2.md`.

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
git checkout tp2
uv sync
```

`uv sync` crée le dossier `.venv` et installe les versions exactes notées dans `uv.lock`, y compris les outils de développement (pytest, ruff, jupyterlab). Ensuite, on met `uv run` devant chaque commande.

Avec conda :

```bash
git clone https://github.com/RHOUATIJihane/energy-pipeline.git
cd energy-pipeline
git checkout tp2
conda create -n mlops python=3.12
conda activate mlops
pip install -e . --group dev
```

Avec conda, on active l'environnement et on enlève simplement `uv run` des commandes.

## Le pipeline

Une seule commande construit toute la table. Le pipeline enchaîne cinq étapes :

```text
ingest  ->  validate  ->  transform  ->  validate  ->  save
```

Il récupère les données (sur les API ou dans la copie figée), vérifie les données brutes, les nettoie et les assemble heure par heure, vérifie la table finale, puis l'enregistre dans `data/processed/energy_hourly.parquet`. Si une vérification échoue, le pipeline s'arrête et n'enregistre rien.

Depuis la copie figée (marche sans internet) :

```bash
uv run python -m energy_pipeline.pipeline --source frozen
```

Depuis les API, sur les 10 derniers jours (ou le nombre de jours donné avec `--days`) :

```bash
uv run python -m energy_pipeline.pipeline --source api --days 10
```

On peut relancer le pipeline autant de fois qu'on veut sans risque : les heures déjà enregistrées ne sont jamais en double, et si une heure revient avec une valeur corrigée, la nouvelle valeur remplace l'ancienne.

Le résultat attendu avec la copie figée est une table de 18190 lignes. Le dossier `data/processed/` n'est pas envoyé sur GitHub, parce que le pipeline peut le recréer à tout moment.

### Réglages

Les réglages (dossier des données, code de la région, coordonnées de Marseille) sont dans `config.toml`. On peut changer le dossier des données avec la variable d'environnement `DATA_DIR`, qui est prioritaire sur le fichier.

## Tests et qualité du code

```bash
uv run pytest
uv run ruff check
uv run ruff format
```

`pytest` doit afficher `12 passed` et `ruff check` doit afficher `All checks passed!`.

## Organisation du projet

- `pyproject.toml` : les dépendances, les outils de développement, la version de Python et les réglages de ruff
- `uv.lock` : les versions exactes installées
- `config.toml` : les réglages du projet
- `src/energy_pipeline/config.py` : lit `config.toml` et la variable `DATA_DIR`
- `src/energy_pipeline/ingest.py` : récupère les données brutes (API ou copie figée)
- `src/energy_pipeline/validate.py` : les schémas pandera qui vérifient les données
- `src/energy_pipeline/transform.py` : les fonctions `clean_consumption`, `clean_weather` et `build_hourly_table`
- `src/energy_pipeline/pipeline.py` : la commande qui enchaîne tout
- `tests/` : les tests automatiques (`test_transform.py`, `test_validate.py`, `test_pipeline.py`)
- `notebooks/messy_notebook.ipynb` : l'ancien notebook, gardé comme archive
- `data/frozen/` : les données figées
- `data/processed/` : la table produite par le pipeline (non envoyée sur GitHub)
- `REPONSES_TP1.md` et `REPONSES_TP2.md` : mes réponses aux questions des TP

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

## Automation

Deux workflows GitHub Actions tournent sur ce dépôt.

- À chaque envoi de code (`git push`) et à chaque pull request, le workflow `tests` lance `ruff check`, `ruff format --check` et `pytest` sur une machine neuve. Le badge en haut de cette page est vert quand tout passe.
- Chaque jour à 05h17 UTC, le workflow `refresh data` lance le pipeline sur les 10 derniers jours, puis enregistre `data/processed/energy_hourly.parquet` dans le dépôt si la table a changé (commit « Refresh data » par `github-actions[bot]`). On peut aussi le lancer à la main avec le bouton Run workflow.

Les résultats sont visibles dans l'onglet Actions du dépôt, et les mises à jour de la table dans l'historique des commits.
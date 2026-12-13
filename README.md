# energy-pipeline

Dépôt GitHub : https://github.com/RHOUATIJihane/energy-pipeline

Ce projet nettoie les données de consommation et de production d'électricité de la région Provence-Alpes-Côte d'Azur (PACA), puis les associe à la météo de Marseille pour obtenir une seule table, avec une ligne par heure. Il entraîne ensuite deux modèles sur cette table, les présente dans une application web et surveille la qualité des données chaque jour.

C'est mon travail pour les TP du cours Processus Data (M2 SID, Aix-Marseille Université). Les réponses aux questions de chaque TP sont dans les fichiers `REPONSES_TP1.md` à `REPONSES_TP6.md`.

## Les données

Les deux fichiers sources sont dans `data/frozen/`. C'est une copie figée, pour que les résultats restent les mêmes à chaque fois.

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

Avec la copie figée, la table de départ fait 18190 lignes.

La table `data/processed/energy_hourly.parquet` est enregistrée dans le dépôt, parce que l'application en a besoin. Un workflow GitHub Actions planifié (`refresh data`) la met à jour chaque jour avec les données des API, lance le monitoring, puis crée un commit « Refresh data ». Elle grandit donc avec le temps.

### Réglages

Les réglages (dossier des données, code de la région, coordonnées de Marseille) sont dans `config.toml`. On peut changer le dossier des données avec la variable d'environnement `DATA_DIR`, qui est prioritaire sur le fichier.

## Les modèles

Deux modèles sont entraînés sur la table horaire (code dans `train.py`) et suivis avec MLflow :

- `high-demand-classifier` : prédit si une journée sera « de forte demande », c'est-à-dire si sa consommation moyenne dépasse un seuil (5228 MW). C'est une forêt aléatoire.
- `daily-profile-clusters` : regroupe les journées en 4 types d'après la forme de leur courbe de consommation (K-means) : jours de semaine froids, chauds, tempérés, et week-ends.

Pour que l'application fonctionne sans MLflow, les modèles sont copiés dans `models/` : un fichier `.joblib` et une carte `.json` (version, run, paramètres, métriques) par modèle. Pour les recréer après un nouvel entraînement :

```bash
uv run python -m energy_pipeline.export_models
```

## L'application

Une application Streamlit affiche quatre onglets : les indicateurs, la prédiction d'un jour de forte demande, les types de journée et le monitoring. Elle n'utilise que ce qui est dans le dépôt.

```bash
uv run streamlit run app/streamlit_app.py
```

Puis ouvrir http://localhost:8501.

Une bannière en haut de la page indique l'âge des données. Elle devient rouge au-delà de 72 heures.

## Monitoring

Le workflow quotidien `refresh data` lance `python -m energy_pipeline.monitoring --check` juste après la mise à jour de la table.

```bash
uv run python -m energy_pipeline.monitoring           # écrit le rapport dans reports/
uv run python -m energy_pipeline.monitoring --check   # idem, et code de sortie 1 si un contrôle échoue
```

**Ce qui est surveillé :**

- la fraîcheur : l'âge de la dernière ligne de la table ;
- la complétude : la part des heures absentes sur les 30 derniers jours ;
- la dérive : les 30 derniers jours comparés aux mêmes jours un an plus tôt (distance de Wasserstein, sur la consommation, la température, le vent, l'humidité et le solaire) ;
- le classifieur : précision et rappel sur les 30 derniers jours, à comparer avec la carte du modèle ;
- les clusters : la part de chaque type de journée, comparée à celle de l'an dernier.

**Seuils :** une alerte est déclenchée si la dernière ligne a plus de 72 heures, ou si plus de 2 % des heures manquent sur les 30 derniers jours. La dérive, le classifieur et les clusters sont affichés dans le rapport mais ne bloquent pas le workflow, parce qu'une dérive peut être normale (météo, saison).

**Un run rouge** veut dire que les données sont trop anciennes ou incomplètes. Il faut lire la ligne `CHECK FAILED` dans le journal du run, puis relancer le workflow quand la source de données est de nouveau disponible. La page complète du rapport (Evidently) est téléchargeable dans l'artefact `monitoring-report`, conservé 14 jours. Le résumé `reports/monitoring.json` est commité par le workflow et lu par l'onglet Monitoring de l'application.

**Qui est prévenu :** GitHub envoie un e-mail à la personne propriétaire du workflow quand un run échoue. Pour prévenir tout le groupe, chaque membre active les notifications Actions du dépôt, ou le workflow envoie un message sur un canal commun.

## Tests et qualité du code

```bash
uv run pytest
uv run ruff check
uv run ruff format
```

`pytest` doit afficher que tous les tests passent, et `ruff check` doit afficher `All checks passed!`. Le test `tests/test_app.py` vérifie que l'application démarre sans erreur, et `tests/test_monitoring.py` vérifie les contrôles de fraîcheur et de complétude.

## Organisation du projet

- `pyproject.toml` : les dépendances, les outils de développement, la version de Python et les réglages de ruff
- `uv.lock` : les versions exactes installées
- `config.toml` : les réglages du projet
- `.github/workflows/` : les workflows GitHub Actions (tests, et rafraîchissement quotidien avec monitoring)
- `src/energy_pipeline/config.py` : lit `config.toml` et la variable `DATA_DIR`
- `src/energy_pipeline/ingest.py` : récupère les données brutes (API ou copie figée)
- `src/energy_pipeline/validate.py` : les schémas pandera qui vérifient les données
- `src/energy_pipeline/transform.py` : les fonctions `clean_consumption`, `clean_weather` et `build_hourly_table`
- `src/energy_pipeline/pipeline.py` : la commande qui enchaîne tout
- `src/energy_pipeline/features.py` : prépare les variables des modèles
- `src/energy_pipeline/kpis.py` : calcule les indicateurs affichés dans l'application
- `src/energy_pipeline/train.py` : entraîne les deux modèles et les enregistre dans MLflow
- `src/energy_pipeline/export_models.py` : copie les modèles de MLflow vers `models/`
- `src/energy_pipeline/monitoring.py` : fraîcheur, complétude, dérive, performance du classifieur et clusters
- `app/streamlit_app.py` : l'application
- `.streamlit/config.toml` : l'apparence de l'application
- `models/` : les modèles exportés (`.joblib`) et leurs cartes (`.json`)
- `reports/` : le résumé de monitoring (`monitoring.json`) ; la page HTML complète n'est pas commitée
- `tests/` : les tests automatiques
- `notebooks/messy_notebook.ipynb` : l'ancien notebook, gardé comme archive
- `data/frozen/` : les données figées
- `data/processed/` : la table produite par le pipeline
- `REPONSES_TP1.md` à `REPONSES_TP6.md` : mes réponses aux questions des TP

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
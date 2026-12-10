# Réponses TP5 — L'application

Dépôt : https://github.com/RHOUATIJihane/energy-pipeline

## Lancer l'application

```bash
git clone https://github.com/RHOUATIJihane/energy-pipeline.git
cd energy-pipeline
uv sync
uv run streamlit run app/streamlit_app.py
```

Puis ouvrir http://localhost:8501.

## Questions

**Q1. Si les prédictions semblent fausses en mars, quels trois éléments de la carte du modèle regarder en premier ?**

1. **Les dates d'entraînement et de test** : le modèle est peut-être trop ancien, ou n'a jamais vu une période comme mars.
2. **Le seuil de « forte demande »** (5228 MW) : il a été fixé à l'entraînement et ne correspond peut-être plus au niveau de consommation actuel.
3. **Les métriques** (F1 = 0,88 sur l'année de test) : elles montrent si le modèle était déjà fragile au départ.

Le `run_id` permet ensuite de retrouver le run MLflow exact pour enquêter.

**Q2. Pourquoi est-il acceptable de charger un fichier `.joblib` ici ?**

Un `.joblib` est un pickle : le charger peut exécuter du code. Ici, c'est acceptable parce que nous avons créé le fichier nous-mêmes, à partir de notre propre entraînement, et qu'il est dans notre propre dépôt. Il a donc le même niveau de confiance que notre code. Ce serait dangereux avec un fichier de source inconnue (téléchargé, envoyé par un utilisateur, ou venant de la pull request d'un inconnu).

**Q3. Que se passerait-il sans `ttl=3600` sur `st.cache_data` ?**

La table resterait en mémoire tant que l'application tourne, car la fonction n'a aucun argument qui pourrait invalider le cache. Après le rafraîchissement quotidien, l'utilisateur verrait toujours les données de la veille, et l'âge affiché dans la bannière continuerait d'augmenter. Seul un redémarrage de l'application corrigerait ça. Avec `ttl=3600`, le fichier est relu au plus une heure plus tard.

**Q4. Pourquoi mettre les calculs dans `src/` plutôt que dans l'application ?**

Les fonctions de `src/` se testent avec pytest, sans lancer de page web, et donnent le même chiffre dans l'application, le rapport de suivi et les tests. L'application se contente d'afficher. Si on remplaçait Streamlit par un autre outil, seule la partie affichage serait à réécrire, pas la logique.

**Q5. Dans une copie propre du dépôt, d'où vient chaque élément ?**

- **Le code** : du clone du dépôt (`src/` et `app/`).
- **Les données** : du fichier commité `data/processed/energy_hourly.parquet`, mis à jour par le workflow de rafraîchissement.
- **Les modèles** : du dossier commité `models/` (fichiers `.joblib` et cartes `.json`), exporté depuis MLflow.
- **Les paquets** : installés par `uv sync`, d'après `pyproject.toml` et `uv.lock`.

Le fichier `mlflow.db` n'est pas nécessaire, car l'application ne parle jamais à MLflow.

## Exercices

- **A.** J'ai ajouté le KPI du TP4, *Renewable share (last day)* : la part de la production solaire, éolienne et hydraulique régionale dans la consommation régionale, pour le dernier jour complet. Sa définition est écrite sous le chiffre.
- **B.** Un curseur règle le seuil de décision (0,5 par défaut). L'application dit en clair si une forte demande est attendue et rappelle le compromis : un seuil plus haut donne moins de fausses alertes mais plus de jours manqués, un seuil plus bas fait l'inverse.
- **C.** Les clusters portent les noms du TP4 : *Cold weekdays*, *Hot weekdays*, *Mild weekdays* et *Weekend days*.
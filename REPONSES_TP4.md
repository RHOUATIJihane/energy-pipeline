# TP4 : Réponses

**Dépôt GitHub :** `energy-pipeline`

## Étape 0 — Nouveaux paquets

J'ai repris les fichiers `pyproject.toml` et `uv.lock` du jour 2, exécuté `uv sync` et ajouté les fichiers locaux de MLflow (`mlflow.db`, `mlruns/` et `mlartifacts/`) au `.gitignore`.

## Partie A — Les indicateurs (KPIs)

Sur mes données, j'obtiens les résultats suivants :
- Nombre de jours : **767**
- Thermosensibilité : **174 MW/°C**
- Seuil de forte demande : **5 200 MW**
- Heure de pointe : **19 h**, observée sur 323 journées.

Ces résultats diffèrent légèrement de ceux du sujet en raison de la présence de données plus récentes.

### Questions

**Question 1.** En juillet, la France est à UTC+2 : minuit à Paris correspond à 22 h UTC. Un regroupement par jour UTC mélangerait donc deux journées locales. L'heure de pointe serait décalée de deux heures en été et d'une heure en hiver, ce qui fausserait les comparaisons saisonnières.

**Question 2.** L'énergie journalière serait sous-estimée, car elle correspond à la somme des consommations horaires. Le pic et son heure pourraient également être mal représentés. La part renouvelable pourrait rester relativement proche si les heures manquantes sont représentatives, mais cela n'est pas garanti.

**Question 3.** La part renouvelable correspond au rapport entre la production renouvelable régionale et la consommation régionale. Elle ne représente pas exactement la part d'électricité renouvelable consommée, car la région peut importer ou exporter de l'électricité. Cette limite doit être précisée dans la définition du KPI et dans le tableau de bord.

### Exercices

- **Exercice A :** Les trois tests demandés ont été ajoutés dans `tests/test_kpis.py`.
- **Exercice B :** Le KPI `weekend_to_weekday_ratio` et ses tests ont été ajoutés dans `kpis.py` et `tests/`.

## Partie B — Un classifieur suivi avec MLflow

### Questions

**Question 4.** La variable `mean_mw` contient directement l'information utilisée pour construire la cible. Son utilisation comme variable explicative introduirait une fuite de données (*data leakage*) et donnerait au modèle accès à une information qui n'est pas disponible au moment de la prédiction.

**Question 5.** Un découpage aléatoire peut placer des journées très proches dans les ensembles d'entraînement et de test, ce qui surestime les performances. Un découpage temporel est plus réaliste, car il reproduit la situation réelle : prédire le futur à partir du passé.

**Question 6.** Calculer le seuil sur toutes les données introduirait des informations de la période de test dans l'entraînement. Dans mon cas, les 150 derniers jours, du 4 juin au 31 octobre 2026, ne contiennent aucune journée dépassant le seuil calculé sur l'entraînement. Le test ne contient donc qu'une seule classe, ce qui empêche une évaluation pertinente du classifieur.

**Question 7.** La baseline constitue une référence simple : elle prédit toujours la classe majoritaire. Son F1 nul et son AUC de 0,5 montrent ses limites. Son enregistrement dans MLflow permet de vérifier que les autres modèles apportent une réelle amélioration.

**Question 8.** `mean_mw_lag1` contribue probablement fortement à la prédiction, car la consommation est généralement persistante d'un jour à l'autre. Une prédiction à plusieurs jours d'avance, sans la consommation de la veille, serait plus difficile et potentiellement plus utile.

**Question 9.** Les paramètres enregistrés dans MLflow permettent de retrouver les périodes d'entraînement et de test ainsi que le seuil utilisé. Ils facilitent ainsi la reproductibilité et la comparaison des expériences.

### Exercices

- **Exercice C :** Les trois tests demandés ont été ajoutés dans `tests/test_features.py`.
- **Exercice D :** Le modèle `KNeighborsClassifier` et ses deux configurations ont été ajoutés. L'enregistrement du modèle dans MLflow a également été vérifié.
- **Exercice E :** La matrice de confusion est désormais enregistrée comme artefact dans MLflow avec `mlflow.log_figure`.

## Partie C — Un clustering suivi de la même façon

### Questions

**Question 10.**
- `silhouette` : mesure la cohésion et la séparation des groupes. Une valeur élevée est préférable.
- `davies_bouldin` : mesure la dispersion des groupes par rapport à leur séparation. Une valeur faible est préférable.
- `stability_ari` : mesure la stabilité des groupes entre plusieurs initialisations. Une valeur proche de 1 est préférable.
- `smallest_cluster_days` : indique le nombre de jours dans le plus petit groupe, afin d'éviter les groupes trop petits.

**Question 11.** Une stabilité de 0,4 indique que les groupes changent fortement selon l'initialisation. Malgré une bonne silhouette, le résultat reste difficile à interpréter et à reproduire. Il n'est donc pas suffisamment fiable pour être présenté.

**Question 12.** Le meilleur score n'est pas nécessairement le résultat le plus utile métier. Avec k = 2, les groupes distinguent principalement les jours d'hiver et d'été. Le choix final doit également tenir compte des besoins des opérateurs et de l'interprétabilité des groupes.

### Exercices

- **Exercice F :** Les résultats du clustering ont été analysés pour k = 2 et k = 4. Le choix retenu est k = 4, qui distingue les week-ends, les jours de semaine d'été, les jours de mi-saison et les jours d'hiver. Sa stabilité, autour de 0,93, reste satisfaisante.
- **Exercice G :** L'algorithme `GaussianMixture` a été ajouté et comparé à KMeans dans MLflow. Le choix final reste KMeans en raison de la meilleure stabilité des groupes.

## Le commit 

Le test fourni dans `tests/test_train.py` a été intégré. Deux captures d'écran de MLflow ont également été ajoutées dans `reports/` : la comparaison des runs de classification et la page d'un modèle enregistré.
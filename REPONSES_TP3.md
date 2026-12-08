# TP3 : réponses

Jihane RHOUATI, M2 SID, Processus Data
Dépôt : https://github.com/RHOUATIJihane/energy-pipeline

## Étape 1 : les tests à chaque envoi

**Question 1: Pourquoi `uv sync --locked`:** Sur un serveur, personne ne surveille l'installation. On veut exactement les versions que j'ai testées. Avec `--locked`, si `pyproject.toml` a été modifié sans que `uv.lock` soit mis à jour, la commande échoue au lieu d'installer en silence d'autres versions. Les résultats restent donc reproductibles, et l'oubli est vu tout de suite.

**Question 2: Deux problèmes de l'ancien notebook:** La machine de GitHub ne voit rien de mon ordinateur. Le notebook aurait donc échoué pour deux raisons : le chemin absolu `C:\Users\etudiant\...`, qui n'existe pas sur le serveur, et `seaborn`, importé mais déclaré nulle part, ce qui donne un `ModuleNotFoundError`.

J'ai ajouté le badge « tests » sous le titre du README. Il est vert.

## Étape 2 : les pull requests

**Question 3: Ce qui a protégé `main`:** Les tests se sont lancés tout seuls sur la pull request #3 (branche `try-max`), sans que je les lance à la main. Le run est devenu rouge. Le log montrait que le test attendait `3500.0` (la moyenne de 3000 et 4000) et recevait `4000` (le maximum). Je savais donc que le code était cassé avant de fusionner. Il est resté sur la branche et n'est jamais arrivé dans `main`. Après avoir remis `.mean()`, la pull request est passée au vert et je l'ai fusionnée.

**Exercice A:** Dans `clean_weather`, j'ai ajouté une ligne qui supprime les lignes où la vitesse du vent est négative, puisque c'est impossible. Une vitesse manquante est gardée. J'ai écrit le test `test_clean_weather_drops_negative_wind` : deux heures dont une à -5 km/h, et le test vérifie qu'il ne reste que celle à 12 km/h. La pull request #4 (branche `fix-negative-wind`) a d'abord échoué sur `ruff format --check`, parce que mon code était mal mis en forme. J'ai lancé `uv run ruff format`, poussé la correction, puis elle est passée au vert et je l'ai fusionnée. Mon historique contient donc deux pull requests fusionnées, la #3 et la #4.

## Étape 3 : le pipeline chaque matin

Le workflow `refresh data` est dans `.github/workflows/refresh.yml`. Je l'ai lancé à la main avec le bouton Run workflow. Il a réussi, et GitHub a enregistré un commit de `github-actions[bot]` qui met à jour la table `data/processed/energy_hourly.parquet`.

**Question 4: Pourquoi 10 jours et pas 1:** Les données récentes sont corrigées plus tard : une valeur « temps réel » est remplacée par une valeur « consolidée ». Reprendre 10 jours à chaque fois permet de récupérer ces corrections. Cela rattrape aussi les jours manqués si un lancement a échoué. Ce chevauchement ne pose pas de problème, parce que `merge_with_existing` supprime les doublons en gardant la nouvelle ligne : relancer ne change rien de plus.

**Question 5: « No new data. »:** Si on relance tout de suite, la table ne change pas, donc le workflow affiche `No new data.` et ne fait pas de commit. C'est mieux qu'un commit vide chaque jour : l'historique reste lisible, et un commit veut dire qu'il s'est vraiment passé quelque chose.

**Question 6: Les limites de Git pour les données:** Premièrement, Git garde chaque version de chaque fichier pour toujours : un fichier binaire qui change tous les jours fait grossir le dépôt sans limite. Deuxièmement, Git n'est pas fait pour interroger des données ni pour gérer des écritures simultanées, et GitHub limite la taille des fichiers. Pour de gros volumes, il faut une base de données ou un espace de stockage.

## Exercice B : un échec de nuit

J'ai changé la plage de `consommation` en `in_range(500, 4000)` sur la branche `test-failure`, et j'ai lancé le workflow refresh data sur cette branche. Le run est rouge. Dans l'étape du pipeline, le log montre que 960 lignes de consommation ont été récupérées, puis le message `validation failed, nothing was saved. 960 problem(s)`, suivi de valeurs comme 4433 ou 5412, au-dessus de la limite de 4000. Les étapes suivantes n'ont pas été lancées, donc rien n'a été enregistré et la table du dépôt n'a pas changé. J'ai ensuite supprimé la branche.

## Étape 4 : les secrets

## Exercice C : un secret dans les logs

J'ai créé un secret `DEMO_API_KEY` dans les réglages du dépôt et ajouté à la fin de `tests.yml` une étape qui affiche la longueur de la clé : le log montre `6`. Quand j'ai remplacé la commande par `echo $DEMO_API_KEY`, le log affiche `***` à la place de la valeur. GitHub masque donc automatiquement les secrets dans les logs. J'ai ensuite retiré l'étape, supprimé la branche et supprimé le secret.

**Question 7. La clé commitée par erreur.** Supprimer le fichier dans un commit suivant ne l'enlève pas de l'historique : n'importe qui qui clone le dépôt peut retrouver l'ancien commit et la clé. Des robots scannent aussi les dépôts publics. La seule vraie solution est de révoquer la clé chez le fournisseur et d'en créer une nouvelle, qu'on garde dans un fichier `.env` ignoré par Git ou dans un secret GitHub.

## Étape 5 : le README

J'ai ajouté une section « Automation » dans le README. Elle explique ce qui tourne à chaque envoi, ce qui tourne chaque jour à 05h17 UTC, et où voir les résultats.

# TP1 : réponses

Jihane RHOUATI, M2 SID, Processus Data
Dépôt : https://github.com/RHOUATIJihane/energy-pipeline

## Étape 1 : lancer le notebook

**1. Première erreur.** Le notebook s'arrête sur `ModuleNotFoundError: No module named 'seaborn'`. En regardant le code, je me suis rendu compte que seaborn n'est utilisé nulle part. J'ai donc simplement supprimé la ligne `import seaborn`, sans rien installer.

**2. Deuxième erreur.** La cellule lit le fichier avec le chemin `C:\Users\etudiant\Downloads\projet_final_v3\data\...`. Ce dossier existe seulement sur l'ordinateur de l'auteur, avec son nom d'utilisateur et son organisation de fichiers. Sur un autre ordinateur, le fichier est introuvable. J'ai remplacé les deux chemins par `../data/frozen/consumption_paca.csv` et `../data/frozen/weather_marseille.csv`, qui partent de l'emplacement du notebook.

**3. Le graphique température et consommation.** Une fois le notebook corrigé, il va jusqu'au bout et j'ai supprimé le fichier `final_final2.csv` qu'il avait créé. Sur le deuxième graphique, les points forment un U. Quand il fait très froid, la consommation est haute, sûrement à cause du chauffage. Elle est la plus basse autour de 15 à 20 °C. Puis elle remonte quand il fait chaud, probablement à cause de la climatisation. L'effet est plus fort par temps froid que par forte chaleur.

**4. Réexécution de la cellule**
J'ai exécuté une deuxième fois la cellule qui divise la consommation par 1000, puis j'ai relancé les cellules suivantes. J'ai constaté que les valeurs de consommation devenaient beaucoup plus petites et que les graphiques étaient écrasés vers zéro.

Cela s'explique par le fait que la cellule modifie directement la colonne de consommation. Lors de la deuxième exécution, la division par 1000 est donc appliquée une nouvelle fois aux valeurs déjà modifiées. Les résultats dépendent ainsi du nombre d'exécutions de la cellule, ce qui rend le notebook difficile à reproduire.

**Question 1 — Obstacles à la réutilisation du notebook**

Plusieurs éléments peuvent empêcher un collègue de réutiliser facilement ce notebook dans six mois :

1. **Dépendances manquantes :** certaines bibliothèques utilisées dans le notebook, comme `seaborn`, ne sont pas déclarées dans les dépendances du projet.
2. **Chemins spécifiques à l'ordinateur :** les chemins absolus utilisés pour accéder aux fichiers peuvent ne pas exister sur un autre ordinateur.
3. **Mélange des responsabilités :** le notebook regroupe plusieurs opérations (chargement, nettoyage, transformation et visualisation) au même endroit.
4. **Ordre d'exécution des cellules :** certaines cellules dépendent des variables créées dans les cellules précédentes et doivent être exécutées dans un ordre précis.
5. **Problèmes de réexécution :** certaines cellules modifient les données en place, ce qui peut produire des résultats différents lorsqu'elles sont exécutées plusieurs fois.
6. **Absence de fonctions réutilisables :** les transformations sont directement écrites dans les cellules plutôt que regroupées dans des fonctions indépendantes.
7. **Absence de tests automatisés :** il n'existe pas de mécanisme permettant de vérifier facilement que les transformations produisent les résultats attendus.
8. **Paramètres intégrés dans le code :** les chemins, coordonnées et autres paramètres ne sont pas centralisés dans un fichier de configuration.

Ces obstacles rendent le notebook difficile à maintenir, à reproduire et à partager avec d'autres utilisateurs.

## Étape 2 : la structure du projet

Dans `pyproject.toml`, les paquets nécessaires au projet sont dans `dependencies` : pandas, pyarrow, requests, pandera et matplotlib. Ceux qui servent seulement aux développeurs sont dans le groupe `dev` : pytest, ruff et jupyterlab. La version minimale de Python est indiquée par `requires-python = ">=3.11"`.

**Question 2 : seaborn.** Si l'auteur m'avait envoyé seulement le notebook, la première cellule aurait planté chez moi avec `ModuleNotFoundError`, sauf si seaborn était déjà installé par hasard. J'aurais dû deviner quoi installer et dans quelle version. Avec `pyproject.toml` et `uv.lock`, la commande `uv sync` installe directement ce qu'il faut, aux bonnes versions. Ici, seaborn ne sert à rien, donc la bonne correction est de supprimer l'import. S'il servait, il faudrait l'ajouter au projet avec `uv add seaborn`.

## Étape 3 : les réglages hors du code

**Question 3 : pourquoi `path.parent / data_dir` et pas `path + "/" + data_dir`.**

La première raison est la portabilité. `pathlib` utilise le bon séparateur selon le système (`/` sur Linux et Mac, `\` sur Windows). Avec un `"/"` écrit à la main, on risque de se tromper. De plus, `path` est un objet `Path`, et on ne peut pas l'additionner avec du texte.

La deuxième raison est que ça marche bien avec les chemins relatifs et absolus. `path.parent / data_dir` part de l'endroit où se trouve `config.toml`, donc le résultat ne dépend pas du dossier depuis lequel on lance le programme. Et si `data_dir` est déjà un chemin absolu, par exemple avec `DATA_DIR`, l'opérateur `/` le garde tel quel. Avec une concaténation de texte, on collerait deux chemins ensemble et on obtiendrait un chemin faux.

## Étape 4 : la logique dans des fonctions

**Question 4 : les doublons.** Dans le fichier brut, quatre horaires apparaissent deux fois : le 30 mars 2025 à 01:00 et 01:30 UTC, et le 29 mars 2026 aux mêmes heures. Aujourd'hui, les deux lignes de chaque paire ont la même nature, donc les deux méthodes donnent le même résultat.

Mais imaginons des données publiées en temps réel puis corrigées. Un même horaire est d'abord publié comme « Données temps réel » avec une valeur provisoire, puis republié comme « Données consolidées » avec la valeur corrigée. Si la ligne provisoire se trouve en premier dans le fichier, `df.drop_duplicates('date_heure')` garde cette ligne, qui est la mauvaise. La fonction `clean_consumption` trie d'abord par priorité, donc elle garde la version la plus fiable. Celle du notebook serait donc fausse. C'est ce que vérifie mon test `test_clean_consumption_prefers_consolidated`.

**Question 5 : pourquoi `raw.copy()`.** Cette ligne règle le problème de la modification en place. Dans le notebook, les tableaux étaient modifiés directement, et c'est pour ça qu'on ne pouvait pas relancer une cellule sans danger. La fonction ne touche pas au tableau qu'elle reçoit et en renvoie un nouveau. Si on l'appelle deux fois sur les mêmes données, on obtient le même résultat, quel que soit l'ordre d'exécution.

**Exercices A et B.** J'ai écrit `clean_weather` et `build_hourly_table` dans `src/energy_pipeline/transform.py`. Sur les données figées, la table finale a bien 18190 lignes et 9 colonnes. Le paramètre `validate="one_to_one"` fait planter la jointure si un horaire apparaît plus d'une fois d'un côté ou de l'autre. Sans lui, un doublon ferait multiplier des lignes sans qu'on s'en aperçoive, et fausserait tous les calculs suivants.

## Étape 5 : ruff

J'ai ajouté `extend-exclude = ["notebooks"]` dans la partie `[tool.ruff]` de `pyproject.toml`, parce que le notebook est gardé comme archive. Ensuite, `uv run ruff check` affiche « All checks passed! » et j'ai lancé `uv run ruff format`.

## Étape 6 : les tests

`uv run pytest` affiche `4 passed`. Pour voir un test échouer, j'ai remplacé `.mean()` par `.max()` dans `transform.py`. Le rapport m'a montré la ligne du test qui plante, la valeur obtenue (4000) et la valeur attendue (3500). Puis j'ai remis `.mean()`.

Voici mes quatre tests, dans `tests/test_transform.py` :

- `test_clean_consumption_averages_within_the_hour` vérifie la moyenne sur l'heure.
- `test_clean_consumption_prefers_consolidated` vérifie qu'on garde la version consolidée (exercice C).
- `test_clean_consumption_converts_text_numbers` vérifie qu'un nombre écrit en texte devient un vrai nombre (exercice C).
- `test_clean_consumption_has_24_hours_on_dst_day` vérifie qu'il y a bien 24 heures le jour du changement d'heure (exercice D).

**Exercice D : pourquoi l'UTC règle le problème.** Le 30 mars 2025, les horloges ont avancé de 02:00 à 03:00 en France, donc la journée locale n'a duré que 23 heures. Une heure n'existe pas ce jour-là en heure locale. À l'automne, c'est l'inverse : une heure existe deux fois, ce qui crée des horaires ambigus ou en double. L'heure UTC ne change jamais : chaque heure existe une seule fois et chaque jour a 24 heures. Les regroupements et les jointures sont donc sans ambiguïté. L'heure locale ne sert qu'à la fin, pour l'affichage.

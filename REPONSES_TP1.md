# TP1 : réponses

Jihane RHOUATI, M2 SID, Processus Data
Dépôt : https://github.com/RHOUATIJihane/energy-pipeline

## Étape 1 : lancer le notebook

**1. Première erreur.** Le notebook s'arrête sur `ModuleNotFoundError: No module named 'seaborn'`. En regardant le code, je me suis rendu compte que seaborn n'est utilisé nulle part. J'ai donc simplement supprimé la ligne `import seaborn`, sans rien installer.

**2. Deuxième erreur.** La cellule lit le fichier avec le chemin `C:\Users\etudiant\Downloads\projet_final_v3\data\...`. Ce dossier existe seulement sur l'ordinateur de l'auteur, avec son nom d'utilisateur et son organisation de fichiers. Sur un autre ordinateur, le fichier est introuvable. J'ai remplacé les deux chemins par `../data/frozen/consumption_paca.csv` et `../data/frozen/weather_marseille.csv`, qui partent de l'emplacement du notebook.

**3. Le graphique température et consommation.** Une fois le notebook corrigé, il va jusqu'au bout et j'ai supprimé le fichier `final_final2.csv` qu'il avait créé. Sur le deuxième graphique, les points forment un U. Quand il fait très froid, la consommation est haute, sûrement à cause du chauffage. Elle est la plus basse autour de 15 à 20 °C. Puis elle remonte quand il fait chaud, probablement à cause de la climatisation. L'effet est plus fort par temps froid que par forte chaleur.

**4. La cellule à ne pas lancer deux fois.** Cette cellule divise la consommation par 1000. Si on la lance deux fois, la colonne est divisée par 1000 une deuxième fois, donc les valeurs deviennent minuscules. Les graphiques en dessous sont alors écrasés vers zéro. Le problème vient du fait que la cellule modifie la colonne directement : elle repart de la valeur déjà modifiée. Le résultat dépend donc du nombre de fois où on l'a lancée, et pas seulement du code écrit.

**Question 1 : ce qui empêcherait un collègue de réutiliser ce notebook dans six mois.**

- Les chemins de fichiers sont écrits en dur et ne marchent que sur l'ordinateur de l'auteur.
- La bibliothèque seaborn est importée mais n'est déclarée nulle part, et aucune version des paquets n'est notée.
- Il faut lancer les cellules dans l'ordre, et une cellule ne doit pas être lancée deux fois. Le résultat dépend de l'état caché du notebook.
- Tout le code est dans des cellules. Il n'y a ni fonctions, ni tests, donc rien à réutiliser ni à vérifier automatiquement.
- Des chiffres apparaissent sans explication (500, 15000, -25, 50, 5.2), et la consommation passe des MW aux GW sans que ce soit dit.
- `warnings.filterwarnings('ignore')` cache les avertissements, qui pourraient pourtant signaler un vrai problème.
- `drop_duplicates` garde une ligne au hasard parmi les doublons, sans règle claire.
- Les noms sont peu clairs (`df2`, `final`, `final2`, `final_final2.csv`) et il n'y a aucun README qui explique les sources, les colonnes ou la façon de lancer le projet.
- Les données ne sont pas figées avec le code, donc l'analyse peut changer si la source change.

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

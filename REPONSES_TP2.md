# TP2 : réponses

Jihane RHOUATI, M2 SID, Processus Data
Dépôt : https://github.com/RHOUATIJihane/energy-pipeline/tree/tp2

## Étape 1 : récupérer les données

**Question 1. Les trois valeurs de `nature`.**

- « Données temps réel » : ce sont des mesures instantanées, prises au fil de l'eau, complétées par des estimations pour les sites qui ne sont pas mesurés à distance. Elles sont provisoires.
- « Données consolidées » : elles remplacent les données temps réel dans les mois qui suivent. Elles viennent des comptages du gestionnaire du réseau (RTE) et ont été vérifiées.
- « Données définitives » : elles remplacent les consolidées l'année suivante, quand tous les partenaires ont envoyé et vérifié leurs comptages.

Pour un rapport, la plus fiable est donc « Données définitives », puis « consolidées ». Le temps réel est à éviter quand on a mieux, parce qu'il peut encore être corrigé.

**Question 2. Les NaN à la fin des données météo.** L'archive météo contient bien les heures récentes, mais les valeurs ne sont pas encore disponibles : d'après la documentation d'Open-Meteo, l'archive (basée sur ERA5) est mise à jour chaque jour avec environ 5 jours de retard. Les heures des derniers jours reviennent donc vides, ce qui donne des NaN. C'est la ligne `df = df.dropna(subset=["temperature_c"])` de `clean_weather` qui s'en occupe : elle retire les heures sans température.

## Étape 2 : valider les données

**Question 3. Intervalle trop étroit ou trop large.** Si l'intervalle de 500 à 15000 MW est trop étroit, une vraie valeur un peu exceptionnelle sera refusée, par exemple pendant une vague de froid ou de chaleur. Le pipeline s'arrêtera alors alors que les données sont bonnes (fausse alerte). S'il est trop large, une valeur absurde passera sans être vue, par exemple une consommation dix fois trop faible à cause d'une erreur d'unité. Il faut donc un intervalle assez large pour accepter les cas rares mais vrais, et assez serré pour attraper les vraies erreurs.

**Exercice A.** J'ai ajouté les sept colonnes manquantes dans `HOURLY_SCHEMA` avec les règles du sujet : `solar_mw`, `wind_mw` et `thermal_mw` sont des nombres supérieurs ou égaux à 0 et peuvent être vides. `hydro_mw` peut être vide et négative (pompage). `temperature_c` est entre -25 et 50, `wind_kmh` entre 0 et 250, et `humidity_pct` entre 0 et 100 avec `coerce=True`. J'ai passé `strict=True` et ajouté la règle qui vérifie que les dates sont triées.

**Question 4. À quoi sert `strict=True`.** Le jour où l'API ajoute une colonne ou en renomme une, la validation échoue tout de suite et dit quelle colonne n'est pas décrite dans le schéma. Sans `strict=True`, une colonne en plus passerait sans bruit et serait enregistrée dans le fichier sans que personne ne l'ait voulu. Avec `strict=True`, le pipeline s'arrête et je peux décider quoi faire de ce changement.

## Étape 3 : une seule commande

J'ai lancé `uv run python -m energy_pipeline.pipeline --source frozen` : le pipeline lit 40657 lignes de consommation et 18192 lignes de météo, puis écrit 18190 lignes horaires, comme dans le sujet.

**Question 5. Parquet contre CSV.** Quand je relis le fichier Parquet, la colonne `timestamp` est du type `datetime64[ns, UTC]` et les autres colonnes sont des `float64`. Avec un CSV, tout est écrit comme du texte : en relisant, `timestamp` revient en simple texte (`object`), donc le type date et l'information « UTC » sont perdus, et il faut tout reconvertir. Parquet garde le type de chaque colonne.

**Question 6. Un problème visible avec les nombres des logs.** Si la ligne `ingest` annonce par exemple 40657 lignes de consommation et que la ligne `transform` annonce 0 ligne horaire (ou très peu), je sais qu'il y a un souci dans le nettoyage ou dans la jointure, par exemple des dates qui ne se correspondent pas entre la consommation et la météo (un décalage de fuseau horaire). De la même façon, une ligne `ingest` à 0 ligne montre que l'API n'a rien renvoyé.

## Étape 4 : le relancer

La deuxième exécution du code de départ échoue, ce qui est le but de la validation : sans elle, le fichier aurait contenu chaque heure en double (36380 lignes) et toutes les moyennes auraient été fausses sans aucune erreur.

**Exercice B.** J'ai réécrit `merge_with_existing`. Elle colle les nouvelles lignes à celles du fichier, supprime les heures en double en gardant la dernière (donc la nouvelle), puis trie par date. J'ai lancé deux fois la commande avec `--source frozen` : les deux fois, le fichier a 18190 lignes. Un test automatique vérifie aussi que la nouvelle valeur remplace l'ancienne et que le résultat est trié.

**Question 7. Pourquoi garder la nouvelle ligne.** Une même heure peut d'abord être enregistrée en « temps réel », avec une valeur provisoire, puis être publiée plus tard en « consolidée » ou « définitive », avec une valeur corrigée. La ligne la plus récente est donc en général la plus fiable, et c'est celle qu'on garde. Cela suppose que les nouvelles données viennent de la même source, qui s'améliore avec le temps.

## Étape 5 : les tests du pipeline

`uv run pytest` affiche `12 passed` : 4 tests du TP1 et 8 tests du TP2.

Les deux tests donnés dans le sujet sont dans `tests/test_pipeline.py`. Le premier vérifie que le pipeline marche sans internet et produit plus de 10000 lignes. Le second le lance deux fois et vérifie que le nombre de lignes reste le même et que les dates sont uniques. Ils travaillent dans un dossier temporaire (`tmp_path`), donc mon vrai dossier `data/` n'est jamais touché, et `no_internet` fait planter tout appel réseau pour prouver que le chemin « frozen » n'en fait aucun.

**Exercice C.**

1. J'ai ajouté `test_pipeline_works_in_path_with_spaces_and_accents`. C'est le premier test, mais avec un dossier de données nommé `Mes données 2026`. Il vérifie que le pipeline fonctionne même si le chemin contient des espaces et des accents, ce qui arrive souvent sur un vrai ordinateur.
2. J'ai créé `tests/test_validate.py` avec deux tests pour `validate_hourly`. Le premier lui donne une petite table correcte de deux lignes et vérifie qu'elle est acceptée. Le second met une consommation à -40 et vérifie que pandera refuse la table : avec `pytest.raises(pandera.errors.SchemaErrors)`, le test réussit quand l'erreur attendue arrive. J'ai ajouté un troisième test qui vérifie qu'une colonne inconnue est refusée, à cause de `strict=True`.

**Exercice D (optionnel).** J'ai ajouté `test_pipeline_rejects_negative_consumption`. Le test copie les données figées dans un dossier temporaire, puis met une consommation à -40 dans la copie du fichier. Il lance `pipeline.main()` en lui donnant ce dossier (avec `monkeypatch.setenv("DATA_DIR", ...)`) et les arguments de la ligne de commande (avec `monkeypatch.setattr("sys.argv", ...)`). Il vérifie ensuite deux choses : le programme s'arrête avec le code 1 (avec `pytest.raises(SystemExit)`), et aucun fichier de sortie n'a été écrit. Cela prouve que la validation arrête le pipeline avant la sauvegarde quand les données sont mauvaises.

J'ai aussi écrit `test_merge_keeps_the_new_row_and_sorts` pour l'exercice B : quand une heure est déjà dans le fichier, la nouvelle ligne la remplace, et le résultat est trié par date.

## Étape 7 : pourquoi `data/processed/` n'est pas dans Git

Le dossier `data/processed/` est dans le fichier `.gitignore`. Il contient la table produite par le pipeline : on peut la recréer à tout moment avec une seule commande, donc inutile de la stocker dans Git. Ce serait aussi un gros fichier binaire qui changerait à chaque exécution et alourdirait le dépôt. Les données brutes figées de `data/frozen/`, elles, sont envoyées, parce qu'on ne peut pas les recréer si l'API change.

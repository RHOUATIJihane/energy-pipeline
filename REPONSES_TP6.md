# Réponses TP6 — Monitoring

Dépôt : https://github.com/RHOUATIJihane/energy-pipeline

## Questions

**Q1. Que signalerait une comparaison avec les 30 jours précédents chaque automne ? Avec tout l'historique ?**
Avec les 30 jours précédents, chaque automne serait signalé comme une dérive : la température baisse et la consommation monte, c'est la saison, pas un défaut. Avec tout l'historique, la référence mélange toutes les saisons : un mois d'hiver ou d'été sera presque toujours « différent » de cette moyenne annuelle. Dans les deux cas, on aurait de fausses alertes régulières.

**Q2. Combien de degrés séparent les deux novembres ? Le pipeline est-il cassé ? Le modèle de l'an dernier est-il valide ?**
Les deux périodes sont séparées d'environ 1 °C (10,99 °C contre 9,99 °C en moyenne). L'écart est faible, mais la distance normalisée (0,32) dépasse le seuil de 0,1, parce que la forme de la distribution diffère aussi (écart-type de 3,36 °C contre 4,24 °C). Le pipeline n'est pas cassé : les deux périodes ont 720 lignes sans valeur manquante, et les contrôles de fraîcheur et de complétude passent. Le modèle de l'an dernier n'est pas forcément invalide : les plages de température se recouvrent (de -0,1 à 18,1 °C contre 0,1 à 19,2 °C), donc le modèle ne sort pas du domaine qu'il a vu. Une dérive des entrées ne prouve pas une perte de performance : il faut mesurer précision et rappel sur les jours récents (exercice C).

**Q3. Pourquoi la dérive ne bloque-t-elle pas le workflow ? Quand la rendre bloquante ?**
La dérive est souvent normale (météo, saison) : la bloquer créerait des alertes constantes, qu'on finirait par ignorer, et relancer le workflow n'y changerait rien. Une donnée trop ancienne ou incomplète est au contraire une vraie panne du pipeline. Je la rendrais bloquante si un modèle en production décide sans contrôle humain, ou si la dérive est brutale sur une seule colonne (capteur en panne, changement d'unité, colonne devenue constante), avec un seuil réglé pour éviter les fausses alertes.

**Q4. Pourquoi `drifted = value > threshold` donnerait-il une mauvaise réponse sans `method=DRIFT_METHOD` ?**
Sans méthode explicite, Evidently a choisi le test de Kolmogorov-Smirnov (K-S), probablement à cause du nombre de lignes (720). Ce test renvoie une p-value : plus elle est petite, plus la dérive est forte (0,0056 pour `solar_mw`, 0,0005 pour `humidity_pct`, 0,000002 pour `temperature_c`, 0 pour `wind_kmh` et `consumption_mw`). Avec la distance de Wasserstein, c'est l'inverse : plus le score est grand, plus la dérive est forte. La ligne `value > threshold` suppose qu'un score grand veut dire dérive : avec des p-values proches de 0, elle répondrait « pas de dérive » pour les cinq colonnes, alors qu'Evidently en détecte cinq sur cinq. La méthode change aussi le résultat : `solar_mw` n'est pas en dérive avec Wasserstein (0,089), mais l'est avec K-S. En fixant la méthode, le sens du score et le seuil restent cohérents avec le code. J'ai remis l'argument.

**Q5. Que perdrait-on sans `if: always()` le matin où le contrôle échoue ?**
Quand une étape échoue, GitHub saute par défaut toutes les étapes suivantes. Sans `if: always()`, la page de rapport ne serait pas sauvegardée en artefact, et la table du jour ainsi que `monitoring.json` ne seraient pas commités. Or c'est justement ce matin-là qu'on a besoin du rapport pour comprendre la panne.

**Q6. Qui reçoit l'e-mail dans un projet de groupe ? Que mettre en place pour que tout le groupe soit prévenu ?**
Seule la personne propriétaire du workflow reçoit l'e-mail (pour un run planifié, celle qui a modifié le workflow en dernier). Pour prévenir tout le groupe : activer les notifications Actions pour chaque membre (Watch du dépôt), ou ajouter une étape `if: failure()` qui envoie un message sur un canal commun (Slack, Discord, e-mail de groupe), ou qui ouvre automatiquement une issue.

## Exercices

- **A.** Trois tests ajoutés dans `tests/test_monitoring.py` : la fraîcheur échoue quand la dernière ligne a 9 jours, la complétude compte 48 heures manquantes, et `failed_checks` renvoie un message quand seule la fraîcheur échoue et aucun quand seule la dérive est signalée.
- **B.** Avec trois jours retirés au milieu du dernier mois, c'est le contrôle de complétude qui détecte le trou : 72 heures manquantes sur 720, soit 10 %, au-dessus du seuil de 2 %. La fraîcheur seule ne l'aurait pas vu, car la dernière ligne reste récente (0 h).
- **C.** Sur les 30 derniers jours, le classifieur a une précision de 0,50 et un rappel de 0,50, contre 0,97 et 0,81 sur la carte du modèle (F1 de 0,88 sur l'année de test). Les deux valeurs baissent, surtout la précision : la moitié des alertes de forte demande sont fausses et la moitié des vraies journées de forte demande sont manquées. Il faut rester prudent : l'échantillon est petit (30 jours) et la période est douce (consommation moyenne de 4683 MW, sous le seuil de 5228 MW), donc il y a probablement peu de jours de forte demande et quelques erreurs suffisent à faire bouger fortement les chiffres. C'est un signal à surveiller, pas la preuve que le modèle est cassé. On pourrait ajouter un seuil minimal sur le rappel pour déclencher une alerte.
- **D.** Part de chaque type de journée sur les 30 derniers jours et sur les mêmes jours un an plus tôt : *Cold weekdays* 60 % contre 76,7 %, *Mild weekdays* 33,3 % contre 13,3 %, *Weekend days* 6,7 % contre 10 %, *Hot weekdays* 0 % dans les deux périodes. Les journées froides reculent et les journées tempérées sont environ deux fois et demie plus fréquentes, ce qui est cohérent avec un mois à peu près 1 °C plus chaud (Q2). Comme chaque période compte seulement 30 jours, chaque journée pèse 3,3 points : l'écart est à surveiller, pas encore à conclure.
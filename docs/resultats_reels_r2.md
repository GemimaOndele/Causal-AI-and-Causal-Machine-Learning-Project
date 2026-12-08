# Résultats réels R2 — première exécution et interprétation

Source : exécution GitHub Actions `real-data-r2`, artefact `r2-real-data-results`, commit de la branche R2.
Les fichiers ont été téléchargés par `scripts/recuperer_donnees.py` puis chargés par `projet_causal.py`.
Audit : NSW 445 (185 traités, 260 contrôles), CPS 15 992 contrôles, Hillstrom 64 000 (21 307 Mens, 21 387 Womens, 21 306 No E-Mail), aucun manquant dans les colonnes contrôlées.

> **Précaution statistique.** Les chiffres ci-dessous proviennent d'une première exécution avec seulement 20 réplications bootstrap (temps CI). Ils sont utiles pour diagnostiquer et rédiger une première interprétation, mais les IC sont provisoires. La CI est maintenant configurée à 200 réplications pour produire les IC de rendu.

## Q4 — Support et équilibre

| Diagnostic | Logit | Gradient boosting |
|---|---:|---:|
| Témoins CPS initiaux | 15 992 | 15 992 |
| Témoins conservés sur support commun | 5 796 (36,2 %) | 2 730 (17,1 %) |
| ESS des témoins pondérés | 106,2 | 71,1 |
| Max. `|SMD|` avant pondération | 2,428 | 2,428 |
| Max. `|SMD|` après pondération | 0,1024 | 0,0960 |

Le gradient boosting passe le seuil diagnostique de 0,1 pour toutes les covariables mesurées ; le logit le manque légèrement pour l'âge (`|SMD|=0,1024`). Le GBM réduit davantage le déséquilibre maximal mais retient moins de témoins et son ESS est plus faible : ses poids concentrent davantage l'information sur un petit nombre de contrôles. Cela doit être discuté comme un compromis équilibre/variance, pas comme une victoire automatique du GBM.

## Q5 — ATT sur re78

Référence expérimentale NSW : **1 794 $**, IC Welch 95 % **[474 ; 3 115]** (185 traités, 260 contrôles).

Comparaison naïve NSW traité vs CPS : **−8 498 $**, IC 95 % **[−9 648 ; −7 347]**. La comparaison brute est donc très fortement biaisée par la sélection des témoins CPS. Le MCO simple `re78 ~ treat` est identique au contraste brut, ce qui est attendu sans covariables.

| Modèle de score | Estimateur | ATT ($) | IC bootstrap 95 % provisoire |
|---|---|---:|---:|
| Logit | G-computation | 1 600 | [685 ; 2 746] |
| Logit | IPW | 1 604 | [78 ; 3 534] |
| Logit | Appariement | 1 339 | [212 ; 3 125] |
| Logit | AIPW | 1 388 | [180 ; 3 660] |
| GBM | G-computation | 1 652 | [778 ; 2 969] |
| GBM | IPW | 1 794 | [764 ; 3 183] |
| GBM | Appariement | 1 509 | [294 ; 4 540] |
| GBM | AIPW | 1 541 | [321 ; 3 929] |

Les estimations ponctuelles observationnelles sont proches de la référence expérimentale, et les IC bootstrap provisoires contiennent la référence pour les quatre méthodes et les deux scores. G-computation est la plus précise dans cette première exécution pour chacun des deux scores (plus petit SE rapporté) ; l'appariement GBM est la moins précise. Ce rapprochement ne prouve pas l'ignorabilité : les facteurs non observés peuvent encore biaiser les résultats.

## Q6 — Placebo re75

| Échantillon | Méthode | Effet placebo ($) | IC bootstrap 95 % provisoire |
|---|---|---:|---:|
| NSW traités vs CPS — logit | IPW | −1 437 | [−2 339 ; −692] |
| NSW traités vs CPS — logit | AIPW | −1 540 | [−2 741 ; −820] |
| NSW traités vs CPS — GBM | IPW | −1 014 | [−1 599 ; −358] |
| NSW traités vs CPS — GBM | AIPW | −1 262 | [−1 865 ; −855] |
| NSW randomisé | IPW | 265 | [−138 ; 648] |
| NSW randomisé | AIPW | 182 | [−167 ; 459] |
| NSW randomisé | Différence brute | 265 | [−335 ; 865] |

Le placebo observationnel est nettement différent de zéro avec les deux modèles : le dispositif NSW traité + CPS ne reproduit pas l'assignation aléatoire sur un résultat pré-traitement. C'est un avertissement empirique important contre une interprétation causale trop confiante, même si les ATT sur re78 sont proches de l'essai. Dans l'essai randomisé, les trois IC placebo contiennent zéro, ce qui est cohérent avec l'assignation aléatoire. Le placebo ne prouve pas à lui seul quelle variable omise cause le biais, mais il met en évidence que l'ajustement observé n'élimine pas toute la sélection.

## Réponses Q4–Q6 à intégrer (version fondée sur les sorties provisoires)

**Q4.** On restreint les témoins seulement car l'ATT porte sur les bénéficiaires NSW : exclure des traités changerait la population cible. Après pondération, le GBM ramène le déséquilibre maximal à 0,096, sous le seuil usuel de 0,1, tandis que le logit reste légèrement au-dessus (0,102 pour l'âge). En contrepartie, le GBM ne conserve que 2 730 témoins et son ESS est de 71 ; le logit a une ESS de 106. L'ESS faible signale une information effective concentrée et donc une incertitude potentiellement importante.

**Q5.** La référence expérimentale est de 1 794 $ (IC 95 % [474 ; 3 115]), alors que la comparaison naïve donne −8 498 $, ce qui illustre le biais de sélection CPS. Les quatre estimateurs corrigés donnent des points entre 1 339 $ et 1 794 $ avec le logit, et entre 1 509 $ et 1 794 $ avec le GBM ; leurs IC provisoires contiennent la référence. La g-computation est la plus précise dans cette première exécution, l'appariement GBM la moins précise. L'AIPW est doublement robuste sous positivité et ignorabilité conditionnelle si au moins le modèle d'issue ou le score est correctement spécifié ; la proximité de l'essai ne prouve pas l'ignorabilité.

**Q6.** Le placebo utilise re75, mesuré avant le programme, sans inclure re75 ni u75 dans l'ajustement. Dans NSW traité vs CPS, IPW et AIPW produisent des placebos négatifs dont les IC provisoires excluent zéro (environ −1 014 à −1 540 $ selon le score et la méthode). Dans l'essai randomisé, les placebos IPW, AIPW et différence brute ont tous des IC contenant zéro. Ce contraste révèle une sélection résiduelle dans la comparaison CPS et fragilise l'hypothèse d'identification observationnelle. Pour un décideur public, les résultats corrigés sur re78 sont encourageants mais ne suffisent pas à justifier une généralisation sans réserve : il faut présenter l'incertitude et le biais détecté par le placebo.

## Sources et limites

- Consignes : `enonce_projet.pdf`, questions Q4, Q5 et Q6.
- Données : URLs, empreintes SHA-256, schémas et effectifs dans `docs/audit_donnees.json`.
- Les CSV bruts ne sont pas ajoutés au dépôt.
- La source OneDrive fournie dans la conversation ne contient pas l'URL de partage (le fichier transmis ne contient que le texte « one drive »). L'alignement avec un kit privé enseignant reste donc à faire dès que son URL SharePoint exacte est disponible.
- La reconstruction du socle Python est indépendante du kit enseignant original ; la compatibilité avec celui-ci n'est pas certifiée.

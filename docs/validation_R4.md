# Validation R4 — Q8–Q9, stabilité du T-learner et chiffres retenus

Auteur : Omar KRARTI (R4), 16 décembre 2026. Base : branche d'intégration de la PR #26.

## En bref

| Point | Statut |
|---|---|
| Effets observés (test A/B, uplift par `womens`, profils) | ✅ Validés, identiques à la PR #24 |
| Règle métier (Qini 0,58 ; 938 $ / 100 000 ; +755 $ vs tous) | ✅ Validée, identique à la PR #24 |
| Chiffres ML (S/T/X/DR, Qini, politiques) | ✅ Validés : on retient la **réexécution reproductible** ; les chiffres d'origine de la PR #24 sont remplacés |
| Réponses Q8 et Q9 | ✅ Validées, chiffres mis à jour ; conclusions inchangées |
| Écart du T-learner à la réexécution | ✅ Expliqué : l'arrêt précoce du gradient boosting est aléatoire, et le T-learner y est le plus sensible |
| S/T-learners et découpage commun avec R3 | ⏳ À confirmer par Aminata (aucune PR R3 pour l'instant) |
| Arrêt précoce du régresseur (`early_stopping`) | ⏳ Choix collectif à faire, voir « Corrections restantes » |

## 1. Reproductibilité

La réexécution du notebook collectif donne des chiffres ML légèrement différents de ceux de la PR #24 (`docs/controle_reexecution_r4.json`). Vérifications faites :

- **Code identique** : `projet_causal.py` et `scripts/preparer_notebook_r4.py` n'ont pas changé depuis le commit 2418518.
- **Données identiques** : même SHA-256 pour Hillstrom, même découpage 70/30, même effet observé sur le test (+3,59 points).
- **Réexécution stable** : uplifts moyens S 3,756 · T 5,013 · X 5,027 · DR 4,914 points, **identiques au bit près** sous Python 3.12 avec scikit-learn 1.4.2, 1.5.2, 1.6.1, 1.7.2 et 1.8.0, avec 1, 2 ou 4 threads. Ce sont exactement les valeurs « réexécutées » de l'intégration.
- **Chiffres d'origine non reproduits** (S 3,881 · T 5,005 · X 5,019 · DR 4,907) : ils viennent de l'environnement de la première exécution (Python 3.12.10, version de scikit-learn non consignée). On ne peut plus le vérifier.

**Décision : on retient la réexécution reproductible.** `results/R4/`, `docs/r4_resultats.json` et `r4_uplift_evaluation.ipynb` ont été régénérés (environnement `requirements-integration-pinned.txt`). Ils sont maintenant identiques à `results/integration/R4/`.

## 2. Pourquoi le T-learner varie

`cp._reg()` garde `early_stopping='auto'` : au-delà de 10 000 lignes, chaque modèle met 10 % de ses données de côté (tirage selon la graine) pour arrêter l'apprentissage. C'est **la seule source d'aléa** des méta-apprenants. Sans arrêt précoce, les résultats ne dépendent plus du tout de la graine (expérience B ci-dessous).

Le T-learner est le plus touché parce que ses deux modèles s'arrêtent à des moments différents : μ̂₁ (traités) s'arrête à 59 itérations, alors que μ̂₀ (témoins) va jusqu'à 100. La différence μ̂₁ − μ̂₀ mélange donc deux niveaux de régularisation. Cela crée de l'hétérogénéité artificielle : le T-learner cible plus de clients (64 % contre 54 à 56 %) et colle moins à la règle métier.

## 3. Contrôle de stabilité (`scripts/r4_stabilite.py`)

Fichiers : `docs/r4_stabilite.json` et `results/R4/stabilite/`.

**A. Graine du régresseur de 0 à 19, découpage fixé (graine 42)**

| | Uplift moyen (points) | Part ciblée | Gain / 100 000 | Qini ×100 test |
|---|---|---|---|---|
| S-learner | 4,1 à 4,5 | 54 à 57 % | 870 à 1 010 $ | 0,71 à 0,85 |
| T-learner | 4,7 à 5,2 | 57 à 62 % | 790 à 1 015 $ | 0,72 à 0,90 |
| X-learner | 4,7 à 5,2 | 54 à 59 % | 920 à 1 030 $ | 0,69 à 0,87 |
| DR-learner | 4,7 à 5,1 | 54 à 58 % | 770 à 1 000 $ | 0,57 à 0,86 |
| Règle métier | — | 55 % | 938 $ | 0,58 |

Les écarts entre la PR #24 et la réexécution (par exemple 862 $ contre 763 $ pour T) sont de l'ordre de cette variabilité. Le S-learner est retenu en validation dans 15 cas sur 20. Dans les 20 cas, la règle a un meilleur Qini que l'apprenant retenu sur la validation interne ; sur ce découpage, l'apprenant retenu, évalué une seule fois sur le test, dépasse ensuite la règle, mais sans écart significatif (IC des écarts contenant 0 pour la graine 42).

**B. Sans arrêt précoce** : les résultats sont identiques pour les 20 graines (S 4,25 · T 4,91 · X 4,92 · DR 4,92 points ; T cible 60 % pour 969 $). Les conclusions ne changent pas.

**C. Découpage 70/30 avec 10 graines différentes** : l'apprenant retenu en validation, puis évalué une seule fois sur le test, ne bat la règle que **2 fois sur 10** (comparaison confirmatoire). Sur la validation, la règle fait mieux que l'apprenant retenu 4 fois sur 10.

*Remarque méthodologique (revue d'Elias).* Le maximum des quatre Qini calculés sur le test (« enveloppe oracle ») dépasse la règle 4 fois sur 10 ; c'est un maximum après sélection sur le test, optimiste par construction. Il est conservé dans `docs/r4_stabilite.json` à titre descriptif seulement et ne fonde aucune conclusion. Le test reste strictement final : aucun hyperparamètre, seuil ou choix de modèle n'en est tiré. La règle rapporte plus qu'« envoyer à tous » **10 fois sur 10**.

→ **Q9 tient** : aucun apprenant ne bat la règle de façon démontrée, et cibler les acheteurs d'articles femmes est la décision robuste.

## 4. Chiffres retenus (test, n = 12 808, graine 42)

| | Valeur |
|---|---|
| Effet moyen observé | +3,6 points [2,4 ; 4,8] ; apprentissage +4,9 ; ensemble des bras Femmes/Aucun (Q7) +4,5 [3,9 ; 5,2] |
| Uplift observé womens = 1 / womens = 0 | +6,2 [4,5 ; 7,8] / +0,5 [−1,1 ; 2,1] points |
| Uplift prédit womens = 1 / womens = 0 | 6,1 à 7,5 / 1,0 à 2,2 points |
| Spearman entre apprenants | 0,75 (DR–T) à 0,92 (T–X) |
| Qini ×100 test | S 0,78 · X 0,78 · T 0,77 · DR 0,72 · règle 0,58 (IC des écarts contenant 0) |
| Qini ×100 validation | règle 0,96 · S 0,74 · X 0,63 · T 0,61 · DR 0,58 → S retenu |
| Politiques τ̂·0,60 > 0,02 | 760 à 970 $, 54 à 64 % ciblés, accord avec la règle de 85 à 99,7 % |
| Règle « womens = 1 » | 940 $ [360 ; 1 520] ; +755 $ [290 ; 1 220] vs tous |
| Envoyer à tous | 180 $ [−560 ; 930] |

Modifications des réponses : Spearman 0,75–0,92 (au lieu de 0,76–0,91) ; uplift prédit womens = 1 de 6,1 à 7,5 points (au lieu de 6,3 à 7,6) ; S-learner 3,8 points, soit −24 % (au lieu de 3,9 et −20 %) ; Qini 0,72–0,78 ; politiques 760–970 $ et 54–64 % ; lecture de la calibration ; l'identification passe par l'ignorabilité issue de la randomisation (formulation alignée sur l'intégration) ; ajout de la référence Q7 et du contrôle de stabilité dans les limites.

## 5. Harmonisation avec R3 (Aminata)

- **Découpage commun** : `cp.preparer_uplift(hill, bras='femmes', resultat='visit', seed=42)`, 70/30 stratifié sur le traitement. Il sert à la fois aux S/T (R3) et aux X/DR (R4).
- **S/T-learners** : R4 les recalcule avec `cp.s_learner` et `cp.t_learner` (régresseur `cp._reg()`). Si Aminata utilise les mêmes fonctions, elle doit trouver S = 3,76 et T = 5,01 points d'uplift moyen sur le test, et les mêmes Qini.
- **Lien avec Q7** : l'effet Femmes vs Aucun sur `visit` est de +4,5 points [3,9 ; 5,2] sur l'ensemble de l'échantillon (SRM : p = 0,90). Le +3,6 points du test R4 est un sous-échantillon de 30 % ; il est compatible.
- **Message commun pour la présentation écrite** : l'e-mail Femmes augmente les visites d'environ 4 à 5 points en moyenne. Ce gain se concentre presque entièrement chez les acheteurs d'articles femmes ; le ML causal confirme ce ciblage, mais ne le dépasse pas.

## 6. Corrections restantes

1. **Aminata (R3)** : confirmer qu'elle utilise le même découpage et les mêmes S/T, et retrouver S 3,76 / T 5,01 points. Il n'y a encore aucune PR R3.
2. **Choix collectif sur l'arrêt précoce** : passer `early_stopping=False` dans `cp._reg()` rendrait les résultats indépendants de la graine (expérience B). Mais ce changement touche le code commun (S/T de R3) et ferait bouger tous les chiffres ML. Ma proposition : **garder la version actuelle pour la remise** et signaler cette limite à la présentation écrite. Je ne l'ai pas modifié sans l'accord d'Aminata et de Gémima.
3. **Notebook collectif** : seul le texte de Q8–Q9 et des lectures R4 a été mis à jour. Ses tableaux R4 étaient déjà ceux de la réexécution. La réexécution intégrale finale prévue par Gémima reste à faire.
4. **PDF** : le paragraphe « Contrôle de réexécution R4 » du générateur est mis à jour. Les PDF sont à régénérer avec `scripts/preparer_livrables_revue.py`.


## Addendum de revue d'intégration — 18 décembre 2026

Cet addendum remplace les statuts historiques ci-dessus lorsqu'ils contredisent l'état courant de la PR #26.

- **Intégration R3 :** la contribution R3 est intégrée depuis la PR #28 dans la branche collective. La revue d'Aminata soumise le 18/12/2026 à 20:01 est marquée `DISMISSED` par GitHub après l'arrivée du commit `bcf57d3` à 20:02 ; elle ne constitue donc pas une approbation active de la tête courante. Les mentions antérieures « aucune PR R3 » et « à confirmer par Aminata » décrivent des états historiques.
- **Protocole R3/R4 :** les résultats intégrés utilisent le split stratifié commun 70/30 (seed 42). La sélection du S-learner est faite sur la validation ; le test reste réservé à l'évaluation finale. La comparaison R3 à taux égal est exploratoire et ne fonde pas la politique retenue.
- **Arrêt précoce :** le choix conservé dans le code commun n'est pas réouvert par cet addendum. Sa variabilité et ses limites sont documentées dans les expériences de stabilité ; aucune modification du code commun n'est proposée ici.
- **Référence R4 à ne pas harmoniser sans preuve source :** `docs/r4_resultats.json` donne 938,16 $ [357,75 ; 1 518,58] pour la règle « womens = 1 » et +755,15 $ [291,82 ; 1 218,49] vs « envoyer à tous ». La revue R4 antérieure d'Omar rapporte 940 $ [360 ; 1 520] et +755 $ [290 ; 1 220]. Les valeurs semblent être des arrondis cohérents, mais les arrondis publiés et les intervalles doivent être harmonisés à partir du même artefact source. En attendant cette confirmation, conserver les valeurs non arrondies du JSON comme valeur de calcul et signaler explicitement l'arrondi dans les PDF ; ne pas modifier le JSON ni les résultats calculés.
- **Validation collective sur `bcf57d3` :** Omar a soumis une revue `APPROVED` le 18/12/2026 à 21:07 ; son approbation R4 est active sur cette tête. La dernière revue d'Aminata (20:01) est `DISMISSED` après le commit de 20:02 et doit être renouvelée. Elias a soumis une revue `COMMENTED` à 21:11, pas une approbation ; sa validation technique finale reste à obtenir. La CI verte ne remplace pas ces validations. La PR #26 reste ouverte, non fusionnée et « pour revue » ; aucune remise institutionnelle n'est attestée.

Référence de calcul : `docs/r4_resultats.json` sur la branche `integration/reprise-2026-12-16`. La CI et les revues doivent être vérifiées sur le SHA courant de la PR, et non sur une tête historique.

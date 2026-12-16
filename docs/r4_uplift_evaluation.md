# R4 — Étapes 8 et 9 : X/DR-learner, Qini, calibration, politique de ciblage

Responsable : Omar KRARTI (R4). Tickets CML-15 à CML-18.

Notebook exécuté : `r4_uplift_evaluation.ipynb`, généré et exécuté par `python scripts/preparer_notebook_r4.py`
(≈ 1 min, graine 42). Figures et tableaux : `results/R4/` ; chiffres clés : `docs/r4_resultats.json`.

## Cadre

E-mail Femmes vs aucun e-mail, résultat `visit`, découpage commun `cp.preparer_uplift` 70/30 (graine 42).
Propension connue e = 0,5 (randomisation), donc l'uplift est identifié grâce à l'ignorabilité issue de la randomisation, sous cohérence et absence d'interférence.
Toute l'évaluation se fait sur le test ; le choix de l'apprenant se fait sur une validation interne
(25 % de l'apprentissage) pour ne pas choisir et évaluer sur le même échantillon.

## Chiffres clés (test, n = 12 808)

> **Validation R4 (Omar, 16/12/2026).** Chiffres ci-dessous = réexécution reproductible (graine 42, Python 3.12, scikit-learn 1.4 à 1.8, 1 à 4 threads : résultats identiques), identiques aux tableaux du notebook collectif (`results/integration/R4/`). Les chiffres d'origine de la PR #24 pour les modèles ML ne se reproduisent pas et sont remplacés. Détail et contrôle de stabilité : `docs/validation_R4.md`.

| | Valeur |
|---|---|
| Effet moyen observé (visit) | +3,6 points [2,4 ; 4,8] (apprentissage : +4,9 [4,2 ; 5,7]) |
| Uplift observé, acheteurs articles femmes | +6,2 points [4,5 ; 7,8] |
| Uplift observé, autres clients | +0,5 point [−1,1 ; 2,1] |
| Spearman entre apprenants | 0,75 à 0,92 |
| Qini ×100 (test) | S 0,78 · X 0,78 · T 0,77 · DR 0,72 · règle métier 0,58 (écarts à la règle : IC contenant 0) |
| Qini ×100 (validation) | règle métier 0,96 · S 0,74 · X 0,63 · T 0,61 · DR 0,58 |
| Gain / 100 000 clients, règle « womens = 1 » | 940 $ [360 ; 1 520], 55 % ciblés |
| Gain / 100 000 clients, politiques τ̂·0,60 > 0,02 | 760 à 970 $, 54 à 64 % ciblés |
| Gain / 100 000 clients, envoyer à tous | 180 $ [−560 ; 930] |
| Règle vs tous (apparié) | +755 $ [290 ; 1 220] |

## Réponses

### Q8 — Réponse

**Les apprenants sont-ils d'accord ?** Oui sur l'essentiel, moins sur le détail. Les corrélations de rang (Spearman) des uplifts prédits vont de 0,75 (DR face à T) à 0,92 (T et X). Les quatre apprenants placent l'essentiel de l'effet chez les clients ayant acheté des articles femmes l'an passé (6,1 à 7,5 points de visite en plus) et prédisent 1 à 2 points pour les autres. L'uplift observé sur le test, sans aucun modèle, confirme cet écart : +6,2 points [4,5 ; 7,8] contre +0,5 point [−1,1 ; 2,1]. Les désaccords portent surtout sur l'ordre *à l'intérieur* de ces deux groupes, là où le signal est faible. Les uplifts moyens de T, X et DR (≈ 5 points) collent à l'effet moyen de l'apprentissage (4,9 points) ; le test donne 3,6 points [2,4 ; 4,8], écart compatible avec le bruit d'échantillonnage. Sur l'ensemble des bras Femmes et Aucun, le test A/B de Q7 (R3) donne +4,5 points [3,9 ; 5,2] : les trois chiffres sont cohérents.

**Profil le plus réactif.** Les clients ayant acheté des articles femmes, en particulier « femmes seulement » (+6,4 points [4,7 ; 8,2]), et plutôt ceux qui achètent sur le Web. Les clients n'ayant acheté que des articles hommes ne réagissent pas à l'e-mail Femmes. Ni la récence ni le statut de nouveau client ne font apparaître d'écart net. C'est cohérent avec le contenu du message.

**Pourquoi le S-learner « gomme » l'effet.** Le traitement n'est qu'une variable parmi d'autres dans un modèle régularisé qui optimise la *prédiction* de Y, pas celle de τ. Si T explique peu de variance face à `history` ou `recency`, les arbres découpent rarement sur T, et la régularisation (feuilles d'au moins 80 clients, pénalité L2, apprentissage lent) rétrécit sa contribution vers 0. τ̂(x) = μ̂(x,1) − μ̂(x,0) est alors biaisé vers zéro et peu hétérogène. On le voit ici : uplift moyen de 3,8 points contre 4,9 points observés sur l'apprentissage où il a été appris (≈ −24 % ; −9 à −17 % selon la graine du régresseur), et 1,0 point seulement chez les clients sans achat femmes.

**Pourquoi le DR-learner calcule φ hors échantillon.** Si μ̂₀ et μ̂₁ étaient appris sur les clients mêmes où l'on calcule φ, les résidus Y − μ̂_T seraient artificiellement petits (sur-apprentissage) et dépendraient du bruit propre à chaque client. Le terme de correction AIPW serait biaisé, et la régression finale apprendrait en partie ce bruit. Le cross-fitting rend l'erreur de μ̂ indépendante de l'observation corrigée. C'est ce qui donne au DR-learner sa double robustesse et une erreur de second ordre seulement (Kennedy, 2023). Ici e = 0,5 est connu exactement, donc E[φ | X] = τ(X) quel que soit μ̂ ; le cross-fitting sert surtout à ne pas gonfler la variance par sur-apprentissage.

### Q9 — Réponse

**Quel classement ?** Aucun ne se détache. Sur le test, les apprenants battent la règle métier (Qini ×100 de 0,72 à 0,78 contre 0,58), mais aucun écart n'est significatif (IC bootstrap de l'écart contenant 0) et, sur dix autres découpages 70/30, l'apprenant retenu en validation puis évalué une seule fois sur le test ne bat la règle que 2 fois sur 10. Sur la validation interne, la règle est en tête. Entre apprenants, la validation retient le S-learner, mais son biais vers zéro le rend peu fiable pour fixer un seuil. Je recommande donc de **classer par la règle métier** pour décider aujourd'hui, et de garder le **X-learner** (ou le DR-learner) comme challenger : leurs prédictions sont les moins bruitées, non rétrécies, et presque identiques sur la décision.

**Le ML causal bat-il la règle métier ?** Pas de façon démontrée. En valeur économique, les politiques « τ̂·0,60 > 0,02 » ciblent 54 à 64 % des clients, presque exactement les acheteurs d'articles femmes (accord de 85 à 99,7 % avec la règle « womens = 1 »). Elles rapportent 760 à 970 $ pour 100 000 clients, contre 940 $ [360 ; 1 520] pour la règle. Le T-learner est le moins stable : il cible le plus de clients (64 %) et rapporte le moins (760 $) ; selon la graine du régresseur, il cible 57 à 62 % des clients pour 790 à 1 020 $. Tout le signal exploitable passe par une variable que le métier connaissait déjà ; le ML causal la confirme et la chiffre plus qu'il ne la dépasse.

**Politique recommandée.** Envoyer l'e-mail Femmes aux seuls clients ayant acheté des articles femmes l'an passé (≈ 55 % de la base). Par rapport à « envoyer à tous », on gagne ≈ 755 $ pour 100 000 clients [290 ; 1 220] (comparaison appariée) ; « envoyer à tous » ne rapporte que 180 $ [−560 ; 930], non distinguable de zéro, avec presque deux fois plus d'e-mails et donc de risque de désabonnement. La courbe de sensibilité confirme que le gain est maximal autour de 50 à 55 % de clients ciblés. Ces montants sont faibles ; l'enjeu principal est d'éviter d'importuner 45 % des clients pour rien.

**Comment valider avant de généraliser.** (1) Un nouveau test randomisé prospectif à trois bras : politique ciblée, envoi à tous et témoin sans e-mail, avec un effectif calculé pour détecter ≈ 750 $ / 100 000 clients. On peut y ajouter un bras « X-learner » pour trancher entre règle et modèle. (2) Mesurer la valeur réelle (`spend`, marge, désabonnements) plutôt qu'une marge supposée de 0,60 $ par visite. (3) Vérifier la stabilité dans le temps : clients et saisonnalité de 2008. (4) Conserver un petit groupe témoin permanent pour suivre la dérive.

**Limites.** Un seul découpage 70/30 pour les chiffres présentés (la décision est vérifiée sur dix autres découpages, `scripts/r4_stabilite.py`) et un seul essai de 2008 ; arrêt précoce aléatoire du gradient boosting, qui fait varier les prédictions selon la graine ; résultat `visit` et marge par visite supposée ; coût de désabonnement forfaitaire ; IC des politiques non corrigés pour multiplicité (sept politiques comparées).

## Hypothèses et limites de la mise en œuvre

- `cp.courbe_qini` : gain Horvitz–Thompson cumulé / N, ex aequo regroupés ; convention reconstruite, à confronter au test original s'il est récupéré.
- X-learner : τ̂ = e·τ̂₀ + (1 − e)·τ̂₁ avec e = 0,5 connu. DR-learner : pseudo-résultat AIPW à 2 plis (`StratifiedKFold`, graine 42).
- IC de Qini : bootstrap apparié stratifié par bras (1 000 tirages). IC des politiques : normaux sur les contributions HT ; écarts entre politiques calculés de façon appariée.
- Les S/T-learners (R3) sont recalculés ici sur le même découpage pour la comparaison ; aucune modification de `projet_causal.py`.
- Arrêt précoce : `cp._reg()` laisse `early_stopping='auto'`, actif dès 10 000 lignes. Chaque modèle met 10 % de ses données de côté (tirage selon la graine) et s'arrête plus ou moins tôt : dans le T-learner, μ̂₁ s'arrête à 59 itérations et μ̂₀ va jusqu'à 100. Cette régularisation asymétrique crée de l'hétérogénéité artificielle et explique que le T-learner soit le plus sensible à la graine (`scripts/r4_stabilite.py`).

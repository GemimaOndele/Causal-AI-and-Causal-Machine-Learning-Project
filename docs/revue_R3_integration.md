# Revue d’intégration R3 — PR #28

Source : Aminata, commit 9ffef7564fd1fa26f68d236dd70930aa8fb31015. Revue et corrections d’intégration : Gémima, 16 décembre 2026.

## Décision

Intégration technique après corrections et reproduction. La contribution n’est pas assimilée à une validation scientifique finale ; Aminata doit relire les corrections et l’équipe approuver les livrables. Aucun vote ou accord d’un autre membre n’est fabriqué.

## Constats et corrections

- La cellule Q7 contenait des caractères littéraux `\n` provoquant une SyntaxError. Ils sont remplacés par des retours à la ligne.
- Les cinq cellules du notebook R3 sont exécutées depuis la racine avec le module partagé. Les CSV agrégés sont régénérés à pleine précision ; les sorties sont enregistrées.
- Les six effets A/B sont reproduits à l’arrondi de cinq décimales. Certains effets CUPED étaient tronqués ; écart maximal 0,00000962. Le Qini S source 0,007802 devient 0,007805492770563057, identique à R4. Les autres Qini et valeurs économiques sont reproduits. L’audit avant correction est dans docs/comparaison_R3_source.json.
- La diagonale du graphique Qini était [0,1] alors que le gain est normalisé par client ; elle est corrigée vers le gain terminal observé.
- Le notebook n’exporte pas les prédictions individuelles et n’affiche pas les premières lignes du CSV brut. Seuls agrégats, figures et résultats statistiques sont publiés.
- Q9 est explicitement exploratoire. Le taux de ciblage égal provient du test ; il ne définit pas une validation confirmatoire. Le classement du test ne sert pas à sélectionner un gagnant. Cette solution correspond à l’alternative descriptive proposée dans la revue d’Elias.
- L’IC de la comparaison à taux égal est recalculé par bootstrap apparié stratifié, 2 000 réplications, graine 42. Le résultat est dans docs/reproduction_R3.json ; les anciens bornes ne sont pas déclarées reproduites.

## Accord avec R4

Même population Womens/No E-Mail, résultat visit, préparation indicatrice, split stratifié 70/30 graine 42 (29 885 apprentissage, 12 808 test), mêmes hyperparamètres, arrêt précoce inchangé. Uplifts moyens S/T/X/DR : 0,03756271310350269 / 0,05012919296433753 / 0,0502689984717478 / 0,049141493570780105. Les quatre moyennes et les quatre Qini concordent avec R4.

R3 rapporte Pearson (0,735 à 0,923) ; R4 Spearman (0,749 à 0,917). La règle de R3 à taux égal rapporte environ 926 $ ; la règle fixe womens=1 de R4 environ 938 $. Ce sont deux politiques différentes, pas une incohérence. Le collectif retient la règle fixe de R4, sans supériorité du ML démontrée.

## À valider

Aminata : corrections, Q7, sortie CUPED, statut exploratoire Q9 et harmonisation S/T. Elias : clôture de ses remarques de revue et validation R2. Omar : confirmation de la formulation commune. Équipe : relecture R1, approbation finale, oral et remise avec preuve. Les tests pédagogiques originaux restent absents.

## Archives mentionnées par l’utilisateur

Les archives OneDrive_Causal_AI_Classe_Epure_V6.zip et Causal_AI_Rendu_Intermediaire_16-12-2026_V4.zip n’ont pas été trouvées dans le workspace ni parmi les ZIP directement présents dans le dossier ChatGPT. Leur contenu et leur publication OneDrive ne sont pas certifiés par cette revue. Ne pas confondre rendu intermédiaire, dossier de revue et remise finale.

Correction documentaire R2 également reprise : IC Q6 IPW/AIPW bootstrap, différence brute randomisée Welch ; chiffres conservés. Convention SMD nommée explicitement, conformément à la rectification d’Elias.

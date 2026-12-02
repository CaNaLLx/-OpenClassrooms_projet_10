# Suivi du barème

Les preuves locales sont distinguées des tâches cloud restantes. Un test du moteur n'est pas un test de fonction serverless déployée.

## Sélectionner l'architecture logicielle

| Critère | Preuve | État |
|---|---|---|
| CE1 — Identifier les briques | Tableaux des composants actuels et cibles dans `docs/architecture.md` | Documenté |
| CE2 — Schématiser les briques | Deux schémas Mermaid : local et cible Azure | Documenté |
| CE3 — Décrire chaque brique | Entrées, fonctions et sorties, puis responsabilités cibles | Documenté |
| CE4 — Actualiser Utilisateurs et Articles | Bases nommées dans le schéma et opérations de création, mise à jour et retrait décrites | Cible documentée ; ingestion réelle à réaliser |

## Concevoir la chaîne IA

| Critère | Preuve | État |
|---|---|---|
| CE1 — Entraîner et tester | Notebook exécuté, métriques, neuf tests et contrôle de 200 utilisateurs aux deux dates | Entraînement et vérifications réalisés |
| CE2 — Tester CF et contenu | Deux scores indépendants, cas et protocole communs, résultats séparés et exemples | Réalisé dans le notebook et les rapports |
| CE3 — Fonction serverless appelée par l'application | Routes `/api/recommend` et `/api/options`, test HTTP sur Core Tools et appel depuis Streamlit | Vérifié en local. Déploiement et vérification sur Azure à réaliser |
| CE4 — Fonctions et classes | Modules `data`, `train`, `evaluate`, `experiment`, classe `Recommender` | Implémenté |
| CE5 — Git et GitHub | Historique Git préservé et branche `codex/comparaison-recommandations` publiée sur GitHub | Versionné et partagé |

## Comparaisons à présenter

- Hit Rate@5, MRR@5 et NDCG@5 sur les mêmes clics futurs.
- Article sans clic avant apprentissage : possibilité de score personnalisé et résultat constaté.
- Nouvel utilisateur : sans préférence, puis après un premier choix.
- Concentration des catégories et similarité des suggestions : indicateurs descriptifs, sans prétendre prouver un effet de bulle à long terme.
- Différence entre meilleure pertinence globale et respect de l'exigence d'articles entrants.

Le support de soutenance présente ces résultats et distingue l'appel HTTP vérifié en local du déploiement sur Azure. Pour la démonstration en ligne, vérifier que les deux routes de la Function App répondent et que Streamlit affiche les cinq articles depuis cette fonction. [Guide de déploiement](azure_function.md)

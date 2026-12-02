# Modèle exporté

Le [notebook](../notebooks/comparaison_approches.ipynb) génère `recommender.npz`. Cet export contient les vecteurs, les historiques et les voisins nécessaires aux deux méthodes.

- `metrics.json` contient les résultats de validation et de test.
- `scenarios.json` contient les exemples affichés dans Streamlit.
- `recommender.npz` est lu en local ou depuis un conteneur Azure privé. [Déploiement](../docs/azure_function.md)

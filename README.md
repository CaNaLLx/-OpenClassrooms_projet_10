# My Content

Streamlit affiche cinq articles pour un utilisateur. Le prototype compare le filtrage collaboratif, le filtrage par contenu et un repère de popularité.

## Lancer en local

Depuis la racine du projet, dans PowerShell :

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```

Le modèle `models/recommender.npz` est créé par le [notebook](notebooks/comparaison_approches.ipynb). Placer les 385 CSV de clics dans `data/brut/clicks/` et les métadonnées dans `data/brut/`. Le notebook ajuste l’ACP depuis `articles_embeddings.pickle` ou utilise les mêmes vecteurs réduits fournis dans le ZIP de dépôt. [Jeu de données Globo.com](https://www.kaggle.com/datasets/gspmoreira/news-portal-user-interactions-by-globocom)

Dans l’interface, choisir un utilisateur et cliquer sur **Afficher cinq articles**. Cocher **Comparer les deux méthodes** pour voir les deux listes. Le choix **Nouvel utilisateur** permet d’essayer avec ou sans premier article apprécié. Les résultats d’évaluation sont sous **Résultats et exemples testés**.

## Comprendre le projet

- [Comparaison des deux modèles](docs/comparaison.md)
- [Architecture locale et cible](docs/architecture.md)
- [Test et déploiement Azure](docs/azure_function.md)
- [Suivi du barème](docs/bareme.md)

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

# My Content

Streamlit affiche cinq articles pour un utilisateur avec le modèle par contenu retenu. Le notebook compare le contenu, le collaboratif et une référence de popularité.

[Ouvrir la démonstration en ligne](https://mycontent-chardon-p10.streamlit.app/)

## Lancer en local

Depuis la racine du projet, dans PowerShell :

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```

Le modèle `models/recommender.npz` est créé par le [notebook](notebooks/comparaison_approches.ipynb). Placer les 385 CSV de clics dans `data/brut/clicks/` et les métadonnées dans `data/brut/`. Le notebook ajuste l’ACP depuis `articles_embeddings.pickle` ou utilise les mêmes vecteurs réduits fournis dans le ZIP de dépôt. [Jeu de données Globo.com](https://www.kaggle.com/datasets/gspmoreira/news-portal-user-interactions-by-globocom)

Dans l’interface, choisir un utilisateur et cliquer sur **Afficher cinq articles**. Le choix **Nouvel utilisateur** montre les recommandations proposées à un profil sans historique.

## Comprendre le projet

- [Comparaison des deux modèles](docs/comparaison.md)
- [Architecture locale et cible](docs/architecture.md)
- [Test et déploiement Azure](docs/azure_function.md)
- [Suivi du barème](docs/bareme.md)

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

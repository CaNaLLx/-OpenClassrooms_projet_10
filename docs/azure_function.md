# Tester et déployer Azure Functions

## Démonstration avec la fonction déployée

Ouvrir le dashboard, choisir un utilisateur et cliquer sur **Afficher cinq articles**. Le choix **Nouvel utilisateur** teste le démarrage sans historique. [Dashboard My Content](https://mycontent-chardon-p10.streamlit.app/)

La Function App `mycontent-chardon-p10-5c0a26` utilise Flex Consumption en France Centre. Le modèle est stocké dans un conteneur privé. Pour utiliser la fonction déployée depuis son PC, se connecter avec `az login` si nécessaire, puis lancer ce bloc depuis la racine du projet.

```powershell
$group = 'rg-mycontent'
$functionApp = 'mycontent-chardon-p10-5c0a26'
az functionapp start -g $group -n $functionApp
$env:AZURE_FUNCTION_URL = 'https://mycontent-chardon-p10-5c0a26.azurewebsites.net/api'
$env:AZURE_FUNCTION_KEY = az functionapp keys list -g $group -n $functionApp --query functionKeys.default -o tsv
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```

## Test local

Le fichier `models/recommender.npz` doit avoir été généré par le notebook. Dans PowerShell, depuis la racine :

```powershell
.\.venv\Scripts\python.exe -m pip install -r azure_function/requirements.txt
.\.venv\Scripts\python.exe -m azure_function.package --start
```

Le lanceur utilise Azure Functions Core Tools v4. Dans un second terminal :

```powershell
(Invoke-RestMethod 'http://localhost:7071/api/recommend?user_id=1956').articles
$env:AZURE_FUNCTION_URL = 'http://localhost:7071/api'
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```

Vérifier que l’interface indique **Calcul par Azure Functions** et affiche cinq articles. `GET /api/options` fournit la liste des utilisateurs. `GET /api/recommend?user_id=1956` applique le modèle retenu à la date la plus récente du jeu. [Exécution locale avec Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local)

## Déploiement

1. Créer une Function App **Python 3.11, Flex Consumption à la demande** et un conteneur Blob privé `models` dans la même région. Déposer `models/recommender.npz` dans le conteneur.
2. Activer l’identité managée système de la Function App et lui donner le rôle **Storage Blob Data Reader** sur le conteneur.
3. Définir les paramètres ci-dessous dans la Function App.
4. Déployer l’archive avec les commandes ci-dessous depuis la racine.
5. Pour la démo en ligne, déployer `app/app.py` depuis la branche GitHub sur Streamlit Community Cloud. Renseigner l’URL HTTPS de la Function App suivie de `/api` et une clé Azure dédiée dans les secrets Streamlit.

| Paramètre Azure | Valeur |
|---|---|
| `BLOB_ACCOUNT_URL` | `https://<compte>.blob.core.windows.net` |
| `BLOB_CONTAINER` | `models` |
| `BLOB_MODEL_NAME` | `recommender.npz` |
| `OPENBLAS_NUM_THREADS` | `1` |

```powershell
az login
.\.venv\Scripts\python.exe -m azure_function.package
az functionapp deployment source config-zip --resource-group "<groupe>" --name "<function-app>" --src ".runtime/azure-function.zip" --build-remote true
```

```toml
AZURE_FUNCTION_URL = "https://<hôte Azure>/api"
AZURE_FUNCTION_KEY = "<clé dédiée>"
```

Depuis la démo en ligne, choisir un identifiant et vérifier les cinq articles. La fonction charge le modèle avec le SDK Blob Storage au premier appel et le garde en mémoire. Le plan Azure est prévu sans instance Always Ready. Blob Storage a sa propre tarification.

[Flex Consumption](https://learn.microsoft.com/azure/azure-functions/flex-consumption-how-to) · [Droits Blob Storage](https://learn.microsoft.com/azure/storage/blobs/assign-azure-role-data-access) · [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

# Tester et déployer Azure Functions

## Test local

Le fichier `models/recommender.npz` doit avoir été généré par le notebook. Dans PowerShell, depuis la racine :

```powershell
.\.venv\Scripts\python.exe -m pip install -r azure_function/requirements.txt
.\.venv\Scripts\python.exe -m azure_function.package --start
```

Le lanceur utilise Azure Functions Core Tools v4. Dans un second terminal :

```powershell
(Invoke-RestMethod 'http://localhost:7071/api/recommend?user_id=1956').article_ids
$env:AZURE_FUNCTION_URL = 'http://localhost:7071/api'
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```

Vérifier que l’interface indique **Calcul par Azure Functions** et affiche cinq articles. Les deux routes sont `/api/options` pour les choix utilisateur et `/api/recommend` pour les suggestions. [Exécution locale avec Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local)

## Déploiement

1. Créer une Function App **Python 3.11, Flex Consumption à la demande** et un conteneur Blob privé `models` dans la même région. Déposer `models/recommender.npz` dans le conteneur.
2. Activer l’identité managée système de la Function App et lui donner le rôle **Storage Blob Data Reader** sur le conteneur.
3. Définir les paramètres ci-dessous dans la Function App.
4. Déployer l’archive avec les commandes ci-dessous depuis la racine.
5. Pour la démo en ligne, déployer `app/app.py` depuis la branche GitHub sur Streamlit Community Cloud. Renseigner l’URL HTTPS de la Function App suivie de `/api` et une clé d’hôte Azure dans les secrets Streamlit.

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
AZURE_FUNCTION_KEY = "<clé d’hôte>"
```

Depuis la démo en ligne, choisir un identifiant et vérifier les cinq articles. La fonction charge le modèle avec le SDK Blob Storage au premier appel et le garde en mémoire. Le plan Azure est prévu sans instance Always Ready. Blob Storage a sa propre tarification.

[Flex Consumption](https://learn.microsoft.com/azure/azure-functions/flex-consumption-how-to) · [Droits Blob Storage](https://learn.microsoft.com/azure/storage/blobs/assign-azure-role-data-access) · [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

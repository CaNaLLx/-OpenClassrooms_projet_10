# Exécuter la fonction Azure

La route `GET /api/recommend?user_id=1956` charge le modèle entraîné et renvoie cinq articles en JSON. Elle utilise la méthode enregistrée dans le modèle. Streamlit utilise aussi `GET /api/options` pour récupérer la liste des utilisateurs, les dates et les préférences proposées.

## Tester sur le PC

Depuis la racine du projet dans PowerShell, installe les dépendances dans `.venv`, puis lance la fonction. Le fichier `models/recommender.npz` doit être présent.

```powershell
.\.venv\Scripts\python.exe -m pip install -r azure_function/requirements.txt
.\.venv\Scripts\python.exe -m azure_function.package --start
```

Le lanceur trouve Core Tools v4 sur le PC ou dans `.runtime/core-tools` et lui fait utiliser le Python de `.venv`. Il prépare automatiquement le dossier d’exécution.

Si le port 7071 est déjà utilisé, teste d’abord la fonction ci-dessous. Pour démarrer sur un autre port, ajoute `--port 7072` et emploie 7072 dans les deux URL. Si ton terminal se trouve dans `.runtime\azure-function`, reviens à la racine avec `Set-Location ..\..` avant de lancer la commande.

Dans un deuxième terminal, teste d’abord la réponse de la fonction.

```powershell
(Invoke-RestMethod 'http://localhost:7071/api/recommend?user_id=1956').article_ids
```

Dans ce même terminal, depuis la racine du projet, lance Streamlit avec l’URL de la fonction.

```powershell
$env:AZURE_FUNCTION_URL = 'http://localhost:7071/api'
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```

Choisis l’utilisateur 1956 dans Streamlit, puis affiche les recommandations. La mention « Recommandations calculées par Azure Functions » signale le mode qui passe par la fonction. Le paramètre facultatif `method=collaborative` permet de comparer les méthodes. Le code de prédiction est celui de `src/recommender.py`.

[Installation et lancement avec Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local) · [Démarrage rapide Python dans VS Code](https://learn.microsoft.com/fr-fr/azure/azure-functions/how-to-create-function-vs-code?pivots=programming-language-python)

Le mode local a été vérifié sur Core Tools 4.17.0. Les réponses pour un utilisateur connu et un nouveau lecteur contiennent cinq articles identiques aux résultats du moteur Python. Streamlit affiche et compare ces résultats en passant par HTTP.

## Choisir le plan et lire le modèle

Chaque requête de Streamlit déclenche une exécution de la fonction. Les décorateurs `@app.route` définissent les deux routes HTTP du projet avec le modèle Python v2 du démarrage rapide Microsoft. [Vidéo Microsoft sur le serverless](https://www.youtube.com/watch?v=coT4IlGQLCw)

La liaison d’entrée Blob peut fournir le contenu d’un blob ou un client à la fonction. Dans My Content, les deux routes passent par le même chargeur. Au premier appel du processus, le chargeur télécharge le modèle dans un fichier temporaire avec le SDK Azure Blob Storage. Les appels suivants sur ce processus réutilisent le modèle chargé. En local, le chargeur lit le fichier du projet. [Liaison d’entrée Blob](https://learn.microsoft.com/fr-fr/azure/azure-functions/functions-bindings-storage-blob-input?tabs=python-v2&pivots=programming-language-python) · [SDK Azure Blob Storage](https://learn.microsoft.com/fr-fr/azure/storage/blobs/storage-blob-download-python)

Le PDF d’OpenClassrooms donne les seuils du plan Consommation classique. Le projet prévoit **Flex Consumption à la demande**, avec zéro instance « Always Ready ». Pour les abonnements admissibles, Microsoft indique **250 000 exécutions et 100 000 Go·s par mois**, partagés dans l’abonnement. Blob Storage est facturé séparément. [PDF OpenClassrooms](https://s3.eu-west-1.amazonaws.com/course.oc-static.com/projects/Ing%C3%A9nieur_IA_P7/Seuils_gratuite%CC%81_Azure.pdf) · [Tarifs Azure Functions](https://azure.microsoft.com/fr-fr/pricing/details/functions/)

## Passer sur Azure

1. Dans Azure, crée une **Function App Python 3.11** avec le plan **Flex Consumption**. Pour ce fichier d’environ 175 Mo, démarre avec une instance de 2 Go. Crée un conteneur Blob privé `models` dans la même région et téléverse `models/recommender.npz` dans ce conteneur.
2. Active l’**identité managée système** de la Function App. Sur le conteneur, attribue à cette identité le rôle **Storage Blob Data Reader**.
3. Dans les variables de la Function App, ajoute les paramètres ci-dessous.

   | Variable | Valeur |
   |---|---|
   | `BLOB_ACCOUNT_URL` | `https://<compte-de-stockage>.blob.core.windows.net` |
   | `BLOB_CONTAINER` | `models` |
   | `BLOB_MODEL_NAME` | `recommender.npz` |
   | `OPENBLAS_NUM_THREADS` | `1` |

4. Depuis la racine du projet, connecte Azure CLI à ton abonnement et déploie l’archive. Le modèle reste dans Blob Storage.

   ```powershell
   az login
   .\.venv\Scripts\python.exe -m azure_function.package
   az functionapp deployment source config-zip --resource-group "<groupe>" --name "<function-app>" --src ".runtime/azure-function.zip" --build-remote true
   ```

5. Dans les variables d’environnement du serveur Streamlit, renseigne `AZURE_FUNCTION_URL` avec l’URL HTTPS de la Function App, suivie de `/api`. Renseigne `AZURE_FUNCTION_KEY` avec une **clé d’hôte** de l’application pour autoriser les deux routes. Vérifie que le résultat contient cinq articles et que l’interface les affiche.

   ```powershell
   $headers = @{ 'x-functions-key' = $env:AZURE_FUNCTION_KEY }
   $result = Invoke-RestMethod "$($env:AZURE_FUNCTION_URL)/recommend?user_id=1956" -Headers $headers
   $result.article_ids
   ```

Le paquet contient la fonction, le moteur Python et le fichier de dépendances. L’application lit `models/metrics.json` et `models/scenarios.json` pour ses onglets d’évaluation.

[Déploiement par archive sur Flex Consumption](https://learn.microsoft.com/azure/azure-functions/deployment-zip-push) · [Accès aux blobs avec une identité Azure](https://learn.microsoft.com/azure/storage/blobs/authorize-access-azure-active-directory)

## Héberger le tableau de bord

Pour une démonstration en ligne, [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) peut lancer `app/app.py` depuis la branche GitHub du projet. Dans **Advanced settings → Secrets**, ajoute au premier niveau les deux variables ci-dessous. Le tableau de bord utilise alors la fonction Azure et les rapports JSON versionnés.

```toml
AZURE_FUNCTION_URL = "https://<function-app>.azurewebsites.net/api"
AZURE_FUNCTION_KEY = "<clé d’hôte>"
```

# Architecture de My Content

## Prototype déployé

```mermaid
flowchart LR
    D[Données Globo.com] --> N[Notebook et scripts]
    N --> M[Modèle NPZ]
    M --> B[Blob Storage privé]
    B --> F[Azure Functions Flex Consumption]
    U[Utilisateur] --> S[Streamlit Community Cloud]
    S -->|Identifiant par HTTPS| F
    F -->|Cinq articles| S
```

- **Notebook et scripts** contrôlent les dates, entraînent et comparent les deux méthodes, puis exportent les résultats.
- **Blob Storage** conserve le fichier NPZ. L’identité managée de la fonction lui donne accès au conteneur privé.
- **Azure Functions** charge le modèle à la demande. `/api/options` donne les identifiants et `/api/recommend?user_id=...` renvoie les cinq articles du modèle retenu.
- **Streamlit** présente les identifiants, transmet le choix et affiche cinq articles. La démo propose aussi un profil sans historique. [Dashboard My Content](https://mycontent-chardon-p10.streamlit.app/)

## Cible pour mettre à jour le catalogue et les profils

```mermaid
flowchart LR
    S[Streamlit en ligne] -->|Demande et recommandations| F[Azure Function HTTP]
    B[Blob Storage privé] -->|Modèle validé| F
    S -->|Inscription, préférence, lecture| I[Ingestion]
    A[Nouvel article ou retrait] --> I
    I --> U[Base Utilisateurs]
    I --> C[Base Articles]
    U --> P[Pipeline de mise à jour]
    C --> P
    P -->|Nouvelle version| B
```

| Brique cible | Rôle |
|---|---|
| Azure Function | Exécuter le classement à la demande et renvoyer cinq articles. |
| Blob Storage | Conserver le modèle versionné. La fonction utilise son identité managée pour le lire. |
| Base Utilisateurs | Créer un profil à l’inscription, puis enregistrer les préférences et les lectures. |
| Base Articles | Ajouter ou modifier la date, la catégorie, la disponibilité et le vecteur d’un article. |
| Pipeline | Actualiser les profils et les voisins, contrôler les résultats et publier le modèle. |

Sans historique, le classement utilise les articles populaires puis récents. Après un premier choix, le contenu forme un profil et le collaboratif utilise les voisins disponibles. Un nouvel article peut être classé par contenu dès qu’un vecteur compatible est disponible. La mise à jour des bases relève de l’architecture cible.

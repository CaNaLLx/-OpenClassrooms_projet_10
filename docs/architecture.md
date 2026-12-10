# Architecture de My Content

## Prototype déployé

```mermaid
flowchart LR
    D[Données Globo.com] --> N[Notebook et scripts]
    N --> M[Modèle NPZ]
    N --> R[Résultats et exemples JSON]
    M --> B[Blob Storage privé]
    B --> F[Azure Functions Flex Consumption]
    U[Utilisateur] --> S[Streamlit]
    S -->|Identifiant par HTTPS| F
    F -->|Cinq articles| S
    R --> S
```

- **Notebook et scripts** contrôlent les dates, entraînent et comparent les deux méthodes, puis exportent les résultats.
- **Blob Storage** conserve le fichier NPZ. L’identité managée de la fonction lui donne accès au conteneur privé.
- **Azure Function** charge le modèle et répond à `/api/options` et à `/api/recommend`. Core Tools permet aussi de tester ces routes en local.
- **Streamlit** présente les identifiants, transmet le choix et affiche cinq articles. Le parcours Streamlit avec les routes Azure déployées a été vérifié sur le PC.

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

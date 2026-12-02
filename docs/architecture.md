# Architecture de My Content

## Prototype

```mermaid
flowchart LR
    D[Données Globo.com] --> N[Notebook et scripts]
    N --> M[Modèle NPZ]
    N --> R[Résultats et exemples JSON]
    M --> F[Azure Function en local]
    U[Utilisateur] --> S[Streamlit]
    S -->|Identifiant par HTTP| F
    F -->|Cinq articles| S
    R --> S
```

- **Notebook et scripts** contrôlent les dates, entraînent et comparent les deux méthodes, puis exportent les résultats.
- **Azure Function** charge le modèle et répond à `/api/options` et à `/api/recommend`. Core Tools exécute ces routes en local.
- **Streamlit** présente les identifiants, transmet le choix et affiche cinq articles. Pour les essais locaux, il peut aussi lire directement le fichier modèle.

## Cible sur Azure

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

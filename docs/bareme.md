# Suivi du barème

## Architecture

- **CE1 et CE2** - Les composants du prototype et de la cible figurent dans les schémas.
- **CE3** - Le document précise ce que fait chaque composant.
- **CE4** - La cible décrit l’ajout et la mise à jour des utilisateurs et des articles. [Architecture](architecture.md)

## Chaîne de recommandation

- **CE1** - Le notebook exécuté prépare les données, évalue les modèles et vérifie l’export.
- **CE2** - Le filtrage collaboratif et le filtrage par contenu sont comparés sur les mêmes cas. [Comparaison](comparaison.md)
- **CE3** - Les routes HTTPS déployées sur Azure et leur appel depuis Streamlit sur le PC ont été testés. Les deux méthodes affichent cinq articles distincts. Pour utiliser le dashboard Streamlit Cloud, la connexion du dashboard à Azure reste à configurer. [Guide Azure](azure_function.md)
- **CE4** - Les modules séparent préparation, entraînement, évaluation et prédiction.
- **CE5** - Le code est versionné sur [GitHub](https://github.com/CaNaLLx/-OpenClassrooms_projet_10/tree/codex/comparaison-recommandations).

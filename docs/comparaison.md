# Comparer les recommandations

## Comment les deux méthodes fonctionnent

- **Collaboratif.** On cherche les articles que les mêmes lecteurs ont consultés. Le modèle garde jusqu’à 50 articles voisins pour chacun et les utilise à partir des lectures récentes de l’utilisateur. Un article sans clic ne possède pas encore de voisins. [Méthode article à article](https://files.grouplens.org/papers/www10_sarwar.pdf)
- **Contenu.** On combine les vecteurs des dix dernières lectures, puis on cherche les articles les plus proches par similarité cosinus. L’ACP réduit les vecteurs de 250 à 64 dimensions. Un article peut être classé dès que son vecteur est disponible. [Profil de contenu](https://www.youtube.com/watch?v=YMZmLx-AUvY) · [Exemple de similarité cosinus](https://github.com/nikitaa30/Content-based-Recommender-System/blob/master/recommender_system.py)
- **Popularité.** Le repère classe les articles d’après le nombre de lecteurs, puis la date de publication.

Les deux méthodes cherchent en priorité les articles publiés au cours des sept jours précédents et excluent les articles déjà lus. On élargit la recherche si nécessaire pour obtenir cinq suggestions.

## Comment la comparaison est faite

La validation utilise les clics du 14 au 16 octobre 2017, puis le test ceux du 16 au 18 octobre. Pour chaque période, les deux modèles apprennent une fois avec les clics qui la précèdent. Les candidats doivent être publiés au moment du clic à retrouver. L’ACP est ajustée avant la validation et réutilisée ensuite.

On tire **2 000 cas par période**. Un cas est le premier clic sur un article encore jamais lu par un utilisateur déjà connu. Les deux méthodes reçoivent les mêmes cas. La décision est prise sur la validation.

| Méthode | Clics retrouvés sur 2 000 en test | Catégories moyennes sur 5 |
|---|---:|---:|
| Collaboratif | 10 (0,50 %) | 4,15 |
| Contenu | 19 (0,95 %) | 2,19 |
| Popularité | 0 (0,00 %) | 3,81 |

Le contenu est retenu dès la validation pour sa capacité à personnaliser les articles sans clic. Sur les **1 573** cibles de test sans clic avant la coupure, il en retrouve **14** et le collaboratif aucune. Le taux de clics retrouvés reste faible. Il décrit ce test historique et la qualité perçue demanderait un essai auprès de lecteurs.

## Deux exemples observés en validation

- **Répétition des sujets.** Pour l’utilisateur **16**, les cinq suggestions de contenu sont de la même catégorie. Les cinq suggestions collaboratives couvrent cinq catégories. L’exemple montre la concentration d’une liste. Un effet de bulle demanderait un suivi sur plusieurs visites.
- **Article sans clic.** L’article **361107**, cliqué par l’utilisateur **808**, arrive troisième avec le contenu. Il est absent des cinq suggestions collaboratives.

Le **13 mars 2018**, date de la dernière publication du jeu, sert d’aujourd’hui dans l’interface. Les mesures de la comparaison restent sur les clics d’octobre 2017. Le choix **Rejouer les dernières consultations** ramène le catalogue à cette période.

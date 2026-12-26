# Audit avant démonstration

Point de départ du dépôt — commit [9d9e5f9](https://github.com/mehdbenguiza/gestion-habilitations-ia/commit/9d9e5f9). Périmètre de cette première passe — évaluation ML, compilation React et parcours de démonstration. Les poids de l’application restent inchangés.

## Pourquoi les résultats changent

| Sur les données synthétiques | Ancien protocole | Groupes disjoints |
|---|---:|---:|
| Demandes de test | 1 049 | 1 049 |
| Vecteurs de test déjà vus à l’entraînement | 118 | 0 |
| Exactitude XGBoost | 88,75 % | 88,27 % |
| F1 macro | 87,54 % | 86,98 % |
| Rappel critique | 88,24 % | 83,61 % |

Les deux jeux de test ne contiennent pas les mêmes demandes. On ne peut donc pas attribuer la différence au seul retrait des doublons. L’ancien calcul à 87,76 % excluait les doublons après entraînement. Le nouveau protocole sépare les groupes avant tout apprentissage. Les identifiants, dates et étiquettes ne définissent pas un groupe.

Dans le nouveau test, XGBoost sous-estime 39 des 238 demandes critiques. Le modèle Gradient Boosting obtient un F1 macro de 88,01 % contre 86,98 % pour XGBoost. Avant de changer de modèle, comparer les erreurs sur les demandes critiques par validation croisée, puis réserver de nouvelles données à la confirmation. Le classement actuel est exploratoire.

Le MLP qui fusionne les signaux est distinct du MLP de comparaison. Le contrôle de fusion retrouve les 3 000 étiquettes sur un deuxième tirage. Le générateur choisit la classe avant de construire des signaux très séparés. Ce résultat indique que le réseau reproduit le simulateur. Pour une validation métier, il faudrait des décisions indépendantes des entrées simulées et une évaluation de toute la chaîne, règles comprises.

## Contrôles réalisés

- Python 3.12, dépendances du dépôt, SQLite isolée. 20 tests réussis, dont deux tests de séparation. Les avertissements de dépréciation restent à traiter.
- Compilation Vite réussie. Les 65 références locales de 18 fichiers passent par un point de configuration partagé. Le JavaScript de production ne contient plus d’adresse locale de l’API. Le bundle dépasse encore 500 ko avant compression.
- Démo hors ligne limitée à quatre exemples sélectionnés pour illustrer les trois classes et une erreur. Les contributions locales SHAP portent sur le score brut de la classe prédite. Vérification logique des douze choix et de la réinitialisation sous Node, sans contrôle visuel du navigateur.

## Avant de publier une application interactive

1. Tester le proxy Nginx avec le moteur Docker actif, notamment la connexion, les redirections et les images. Le moteur Docker n’était pas accessible pendant cette passe.
2. Utiliser des comptes et des volumes dédiés. Désactiver les envois de courriels, les intégrations réelles et la persistance des corrections dans les modèles. Le montage actuel des modèles permet des écritures.
3. Exiger une configuration de production explicite, vérifier les autorisations de diffusion et retirer toute identité bancaire non autorisée.
4. Aligner séparément les scripts d’entraînement et de réentraînement sur le protocole d’évaluation avant de produire de nouveaux poids. Les métriques du README proviennent des scripts d’évaluation.

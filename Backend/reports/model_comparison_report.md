# Rapport de Comparaison des Modèles ML
**Projet** : Gestion Intelligente des Habilitations — PFE BIAT  
**Date** : 26/12/2026 à 22:19
**Dataset** : 5242 tickets d'entraînement  

---

## Résumé Exécutif

Cinq algorithmes de Machine Learning ont été évalués sur un jeu de données de **5242 tickets d'habilitation bancaire** (groupes disjoints, 1049 demandes de test, validation croisée sur les données d’entraînement).

**Le modèle le plus performant est : 🏆 Gradient Boosting**

| Métrique | Résultat |
|---|---|
| Accuracy | **89.13%** |
| F1-Score Macro | **88.01%** |
| Validation Croisée 5-Fold | **88.7%** |

---

## Tableau Comparatif Complet

| Rang | Modèle | Accuracy | F1 Macro | F1 Weighted | Précision | Rappel | CV 5-Fold | Train (s) | Inférence (ms) |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | 🥇 **Gradient Boosting** | 89.13% | 88.01% | 89.15% | 88.8% | 87.4% | 88.7% (±0.82%) | 5.861s | 19.03ms |
| 2 | 🥈 **XGBoost** | 88.27% | 86.98% | 88.31% | 87.65% | 86.5% | 88.36% (±1.07%) | 1.087s | 14.74ms |
| 3 | 🥉 **Random Forest (v2.0)** | 84.84% | 83.59% | 84.95% | 84.9% | 82.82% | 84.0% (±1.26%) | 1.118s | 59.81ms |
| 4 |    **Réseau de Neurones (MLP)** | 82.17% | 80.91% | 82.25% | 82.13% | 80.05% | 79.94% (±1.28%) | 3.462s | 5.33ms |
| 5 |    **Decision Tree** | 81.12% | 79.67% | 81.17% | 79.2% | 80.23% | 80.04% (±1.74%) | 0.036s | 2.16ms |

---

## Rapport de Classification Détaillé — Gradient Boosting

| Classe | Précision | Rappel | F1-Score | Support |
|---|:---:|:---:|:---:|:---:|
| **BASE** | 92.21% | 94.67% | 93.42% | 525 |
| **CRITICAL** | 94.88% | 85.71% | 90.07% | 238 |
| **SENSITIVE** | 79.32% | 81.82% | 80.55% | 286 |
| **Avg Weighted** | 89.30% | 89.13% | 89.15% | 1049 |

---

Le classement par F1 macro est descriptif. Le test ne sert pas à ajuster les paramètres. Les données sont synthétiques et ces résultats ne mesurent pas le moteur de fusion.
---

*Rapport généré automatiquement le 26/12/2026 à 22:19 par le script `compare_models.py`*

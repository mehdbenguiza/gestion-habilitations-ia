# Gestion intelligente des habilitations IT

[![Backend CI](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/frontend-ci.yml/badge.svg)](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/frontend-ci.yml)

Application web qui classe les demandes d'accès informatique d'une banque selon leur risque, repère les comportements anormaux et explique chaque décision à l'administrateur. Projet de fin d'études réalisé en 2026 dans le contexte de la BIAT.

> **In English:** a full-stack app (FastAPI, React) that scores IT access requests with XGBoost, flags unusual behaviour with Isolation Forest and explains each decision with SHAP. All data is synthetic.

## Ce que fait l'application

- **Classe chaque demande** en trois niveaux : `BASE`, `SENSITIVE` ou `CRITICAL`.
- **Détecte les anomalies** : horaires inhabituels, week-end, volume de demandes, profils atypiques.
- **Explique la décision** avec les variables qui ont le plus pesé (valeurs SHAP).
- **Laisse la main à l'humain** : l'administrateur approuve ou corrige, et ses corrections servent à réentraîner XGBoost.
- **Protège les accès** : authentification JWT, code de vérification pour les demandes critiques, révocation automatique des accès expirés, journal d'audit.

## Comment la décision est prise

```mermaid
flowchart LR
    D[Demande d'accès] --> X[XGBoost<br/>niveau de risque]
    D --> R[Règles métier]
    D --> T[Justification<br/>analyse par mots-clés]
    D --> I[Isolation Forest<br/>+ règles d'anomalie]
    E[Historique de l'employé] --> C[Score de confiance]
    X & R & T & I & C --> M[Réseau de neurones MLP<br/>fusion]
    M --> A[Décision proposée<br/>+ explication SHAP]
    A --> H[Administrateur]
    H -. corrections .-> X
```

Une demande classée `CRITICAL` par XGBoost n'est jamais rétrogradée par la fusion.

## Résultats

Classifieur XGBoost, mesuré sur 1 049 demandes mises de côté pour le test (20 % des données) :

| Mesure | Valeur |
|---|---|
| Exactitude | **88,75 %** |
| F1 macro | **87,54 %** |
| AUC macro | **0,975** |
| Validation croisée (5 plis) | **90,10 %** (± 0,84) |
| Rappel sur `CRITICAL` | **88,24 %** |

| Matrice de confusion | Courbes ROC |
|---|---|
| ![Matrice de confusion](docs/results/confusion_matrix.png) | ![Courbes ROC](docs/results/roc_curve.png) |

Une seule demande `CRITICAL` sur 238 est classée `BASE`. La plupart des erreurs concernent la classe intermédiaire, `SENSITIVE`.

**Variables les plus influentes**

![Importance SHAP](docs/results/shap_importance.png)

**Comparaison de cinq algorithmes**

| Modèle | Exactitude | F1 macro | Validation croisée |
|---|---|---|---|
| Gradient Boosting | 89,04 % | 87,64 % | 89,83 % |
| **XGBoost (retenu)** | 88,75 % | 87,54 % | **90,10 %** |
| Random Forest | 85,03 % | 83,98 % | 85,25 % |
| Arbre de décision | 81,79 % | 81,04 % | 83,33 % |
| Réseau de neurones (MLP) | 78,65 % | 76,66 % | 81,53 % |

XGBoost et Gradient Boosting sont presque à égalité. XGBoost a été retenu pour sa meilleure validation croisée et son inférence plus rapide. Détails dans le [rapport de comparaison](Backend/reports/model_comparison_report.md).

Pour refaire les mesures et les graphiques :

```bash
cd Backend
python scripts/evaluate_model.py
```

## Limites

- **Données synthétiques.** Les 5 242 demandes et les 250 employés ont été générés, car les données réelles de la banque sont confidentielles. Ces résultats ne prédisent pas les performances en production.
- **Doublons.** 118 demandes de test ont un double exact dans l'entraînement. Sans elles, l'exactitude est de 87,8 %.
- **Fusion non évaluée ici.** Le réseau de fusion est pré-entraîné sur des exemples simulés. Les chiffres ci-dessus concernent XGBoost seul.
- **Analyse de texte simple.** La justification est notée par mots-clés, sans modèle de langue.

## Technologies

| Partie | Outils |
|---|---|
| IA | XGBoost, scikit-learn (Isolation Forest, MLP), SHAP, pandas |
| Backend | Python 3.11, FastAPI, SQLAlchemy, Pydantic, MySQL ou SQLite |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, MUI, Recharts |
| Qualité | Pytest (18 tests), flake8, Bandit, Locust |
| DevOps | Docker, Docker Compose, GitHub Actions |

## Lancer le projet

### Avec Docker

```bash
git clone https://github.com/mehdbenguiza/gestion-habilitations-ia.git
cd gestion-habilitations-ia
cp .env.example .env        # puis remplir les valeurs
docker compose up --build
```

| Service | Adresse |
|---|---|
| Interface | http://localhost |
| API | http://localhost:8000 |
| Documentation de l'API | http://localhost:8000/docs |

### En local

Il faut Python 3.11, Node.js 20 et une base MySQL (adresse dans la variable `DATABASE_URL`).

```bash
# Backend
cd Backend
python -m venv venv
venv\Scripts\activate       # Linux et macOS : source venv/bin/activate
pip install -r requirements.txt
python run.py

# Frontend, dans un autre terminal
cd FrontendPFE
npm ci
npm run dev                 # http://localhost:5173
```

Pour créer des comptes de démonstration, remplacez d'abord les identifiants dans `Backend/scripts/setup_users.py`, puis lancez le script.

## Tests et intégration continue

```bash
cd Backend
pytest tests/ -v --cov=app
```

| Pipeline | Étapes |
|---|---|
| Backend CI | flake8, Pytest avec couverture, image Docker et contrôle de santé |
| Frontend CI | compilation Vite, image Docker, démarrage de Nginx |

## Organisation du dépôt

```
Backend/
  app/           API, modèles de données, services d'IA, tâches planifiées
  data/          données synthétiques
  models/        modèles entraînés
  scripts/       génération des données, entraînement, évaluation
  tests/         tests Pytest
FrontendPFE/     interface React
docs/results/    mesures et graphiques
```

## Auteur

Mehdi Benguiza, ingénieur en génie logiciel (ENICarthage, 2026) · [GitHub](https://github.com/mehdbenguiza)

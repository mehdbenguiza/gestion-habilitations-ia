# Gestion intelligente des habilitations IT

[![Backend CI](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/frontend-ci.yml/badge.svg)](https://github.com/mehdbenguiza/gestion-habilitations-ia/actions/workflows/frontend-ci.yml)

Application web qui classe les demandes d'accès informatique d'une banque selon leur risque, repère les comportements anormaux et explique chaque décision à l'administrateur. Projet de fin d'études réalisé en 2026 dans le contexte de la BIAT.

> **In English:** a full-stack app (FastAPI, React) that scores IT access requests with XGBoost, flags unusual behaviour with Isolation Forest and explains each decision with SHAP. All data is synthetic.

## Démonstration hors ligne

[Télécharger la démo HTML](docs/demo/index.html?raw=1) et ouvrir le fichier dans un navigateur. Classez quatre demandes et comparez vos décisions aux étiquettes synthétiques. Le quatrième cas montre une erreur du modèle. Les prédictions et les explications SHAP sont précalculées. Aucun compte, serveur ou accès à la banque n’est nécessaire.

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
| Exactitude | **88,27 %** |
| F1 macro | **86,98 %** |
| AUC macro | **0,9775** |
| Validation croisée (5 plis) | **88,36 %** (± 1,07) |
| Rappel sur `CRITICAL` | **83,61 %** |

| Matrice de confusion | Courbes ROC |
|---|---|
| ![Matrice de confusion](docs/results/confusion_matrix.png) | ![Courbes ROC](docs/results/roc_curve.png) |

Sur 238 demandes critiques, 199 sont classées critiques, 34 sensibles et 5 standard. Une revue humaine reste nécessaire.

**Variables les plus influentes**

![Importance SHAP](docs/results/shap_importance.png)

Les neuf champs utilisés par le modèle définissent les groupes. Toutes les lignes d’un groupe restent du même côté de la séparation. Les cinq plis de validation croisée sont construits exclusivement sur les 4 193 lignes d’entraînement. Les encodeurs sont ajustés dans chaque pli.

[Comparaison des cinq modèles](Backend/reports/model_comparison_report.md) · [Détail des mesures](docs/results/metrics.json) · [Audit et limites](docs/audit.md)

Pour refaire les mesures et les graphiques :

```bash
cd Backend
python scripts/evaluate_model.py
python scripts/compare_models.py
python -m scripts.evaluate_fusion
python -m scripts.export_demo
```

## Limites

- **Données synthétiques.** Les 5 242 demandes et les 250 employés ont été générés, car les données réelles de la banque sont confidentielles. Ces résultats ne prédisent pas les performances en production.
- **Doublons.** Aucun vecteur de test identique à un vecteur d’entraînement. Ce protocole ne garantit pas la généralisation à de nouveaux employés.
- **Fusion.** Le [contrôle du MLP](docs/results/fusion_simulation.json) utilise des entrées synthétiques dérivées de la classe cible. Il ne mesure pas le système complet.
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

Le frontend utilise `http://127.0.0.1:8000` en développement et le proxy Nginx `/api` en production. Pour un autre hébergement, définir `VITE_API_URL` lors de la compilation. Cette URL est publique.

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

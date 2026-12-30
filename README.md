# DATA QUEST

**Learn Data. Build Intelligence. Level Up.**

DATA QUEST est une académie interactive et gamifiée pour apprendre le Big Data, la Data Science et l’Intelligence Artificielle. Ce repository contient les **Phases 1 et 2 — Foundation et Learning Engine** : une application Next.js, une API FastAPI, une authentification JWT réelle, PostgreSQL, Redis, Docker Compose, un design system responsive et un parcours Python interactif.

## Stack

- Frontend : Next.js, React, TypeScript, Tailwind CSS, composants UI réutilisables, Lucide, Framer Motion et Recharts.
- Backend : Python 3.12, FastAPI, SQLAlchemy, Pydantic et Alembic.
- Données : PostgreSQL et Redis.
- Authentification : inscription, connexion, mot de passe hashé avec bcrypt et jeton JWT.
- Learning Engine : écoles, parcours, cours, modules, leçons, exercices, corrections, progression et transactions XP idempotentes.
- IA : prévue en Phase 4 avec une abstraction de provider et Mistral API ; aucune clé IA n’est exposée au frontend.

## Structure

```text
.
├── backend/                 # API FastAPI, modèles SQLAlchemy, seed Python, migrations et tests
├── frontend/                # Application Next.js, catalogue, parcours et lecteur de leçon
├── docs/                    # Architecture, base de données, API et vérification
├── docker-compose.yml       # PostgreSQL, Redis, API et frontend
├── .env.example             # Configuration exemple
└── README.md
```

## Démarrage avec Docker Compose

Prérequis : Docker avec le plugin Compose.

```bash
cp .env.example .env
# Remplacer JWT_SECRET_KEY par une valeur aléatoire longue.
docker compose up --build
```

- Frontend : [http://localhost:3000](http://localhost:3000)
- API : [http://localhost:8000](http://localhost:8000)
- Documentation interactive : [http://localhost:8000/docs](http://localhost:8000/docs)

Le démarrage de l’API exécute les migrations Alembic et insère le parcours Python Academy de manière idempotente. PostgreSQL et Redis sont persistés dans des volumes Docker.

## Développement local

### API

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export JWT_SECRET_KEY="une-cle-locale-longue-et-aleatoire"
export DATABASE_URL="sqlite:///./dataquest.db"
uvicorn app.main:app --reload --port 8000
```

Pour utiliser PostgreSQL localement, renseigner `DATABASE_URL` avec l’URL SQLAlchemy correspondante et exécuter `alembic upgrade head`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Par défaut, le frontend appelle `http://localhost:8000/api`. Cette valeur peut être changée avec `NEXT_PUBLIC_API_URL`.

## Tests et vérifications

```bash
cd backend
pytest

cd ../frontend
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=high
```

Les tests API utilisent SQLite en mémoire pour rester reproductibles sans service externe. Ils couvrent l’authentification, le hashage des mots de passe, le parcours Python, la non-exposition des corrections, les quiz, la completion des leçons, la progression et l’idempotence des XP.

## API

| Méthode | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Santé de l’API |
| POST | `/api/auth/register` | Créer un compte |
| POST | `/api/auth/login` | Obtenir un jeton JWT |
| GET | `/api/auth/me` | Lire le profil authentifié |
| GET | `/api/learning/schools` | Lister les écoles et leurs parcours |
| GET | `/api/learning/paths/{slug}` | Lire un parcours et ses leçons |
| GET | `/api/learning/lessons/{id}` | Lire une leçon sans ses corrections |
| POST | `/api/learning/exercises/{id}/submit` | Soumettre une réponse et obtenir la correction |
| POST | `/api/learning/lessons/{id}/complete` | Terminer une leçon et attribuer ses XP une seule fois |
| GET | `/api/learning/progress` | Lire la progression et le total XP |

## Feuille de route

- **Phase 1 — Foundation** : application navigable, authentification et design system.
- **Phase 2 — Learning Engine** : écoles, cours, leçons, exercices, corrections et progression Python.
- **Phase 3 — Gamification** : niveaux, streaks, gems, badges et classements.
- **Phase 4 — AI** : QUESTY AI avec Mistral API et quotas.
- **Phase 5 — Premium** : plans freemium et contrôle d’accès côté backend.
- **Phase 6 — Admin** : gestion du contenu, utilisateurs, analytics et audit.
- **Phase 7 — Pratique** : environnements de code isolés, projets, examens et certificats.
- **Phase 8 — Production** : tests étendus, sécurité, performance, déploiement et monitoring.

## Sécurité

Ne jamais committer `.env`, de clés API ou de secrets. Les mots de passe sont hashés et les jetons sont signés côté serveur. Les corrections ne sont exposées qu’après soumission. L’exécution de code étudiant, les paiements et les quotas IA ne sont pas activés dans ces phases.

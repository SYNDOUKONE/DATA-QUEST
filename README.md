# DATA QUEST

**Learn Data. Build Intelligence. Level Up.**

DATA QUEST est une académie interactive et gamifiée pour apprendre le Big Data, la Data Science et l’Intelligence Artificielle. Ce repository contient la **Phase 1 — Foundation** : une application Next.js, une API FastAPI, une authentification JWT réelle, PostgreSQL, Redis, Docker Compose et un design system responsive.

## Stack

- Frontend : Next.js, React, TypeScript, Tailwind CSS, shadcn-style UI components, Lucide, Framer Motion et Recharts.
- Backend : Python 3.12, FastAPI, SQLAlchemy, Pydantic et Alembic.
- Données : PostgreSQL et Redis.
- Authentification : inscription, connexion, mot de passe hashé avec bcrypt et jeton JWT.
- IA : prévue en Phase 4 avec une abstraction de provider et Mistral API ; aucune clé IA n’est exposée au frontend.

## Structure

```text
.
├── backend/                 # API FastAPI, modèle SQLAlchemy, migrations et tests
├── frontend/                # Application Next.js et design system
├── docs/                    # Architecture, base de données et API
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

Le démarrage de l’API exécute les migrations Alembic. PostgreSQL et Redis sont persistés dans des volumes Docker.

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
```

Les tests API utilisent SQLite en mémoire pour rester reproductibles sans service externe. Les tests couvrent l’inscription, la connexion, le profil authentifié, les erreurs d’authentification et le hashage des mots de passe.

## API Phase 1

| Méthode | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Santé de l’API |
| POST | `/api/auth/register` | Créer un compte |
| POST | `/api/auth/login` | Obtenir un jeton JWT |
| GET | `/api/auth/me` | Lire le profil authentifié |

## Feuille de route

- **Phase 1 — Foundation** : application navigable, authentification et design system.
- **Phase 2 — Learning Engine** : écoles, cours, leçons, exercices et progression Python.
- **Phase 3 — Gamification** : XP, niveaux, streaks, gems, badges et classements.
- **Phase 4 — AI** : QUESTY AI avec Mistral API et quotas.
- **Phase 5 — Premium** : plans freemium et contrôle d’accès côté backend.
- **Phase 6 — Admin** : gestion du contenu, utilisateurs, analytics et audit.
- **Phase 7 — Pratique** : environnements de code isolés, projets, examens et certificats.
- **Phase 8 — Production** : tests étendus, sécurité, performance, déploiement et monitoring.

## Sécurité

Ne jamais committer `.env`, de clés API ou de secrets. Les mots de passe sont hashés et les jetons sont signés côté serveur. Le code execution des étudiants, les paiements et les quotas IA ne sont pas activés dans cette phase.

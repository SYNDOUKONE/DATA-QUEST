# Architecture DATA QUEST — Phases 1 et 2

## Principe

Une architecture modulaire en monorepo est privilégiée aux microservices pour faciliter le développement, les tests et le déploiement initial.

```text
Navigateur / PWA
      |
      v
Next.js frontend
      |  REST JSON / JWT
      v
FastAPI backend
      |                 |
      v                 v
PostgreSQL            Redis
```

## Modules frontend

- `app/` : pages publiques, authentification, tableau de bord, catalogue et lecteur de leçon.
- `components/` : shell responsive, provider d’authentification, QUESTY, cartes d’exercices et composants UI.
- `lib/api.ts` et `lib/learning-api.ts` : clients HTTP typés.
- `types/` : contrats TypeScript partagés avec l’API.

## Modules backend

- `app/config.py` : configuration par variables d’environnement.
- `app/database.py` : engine SQLAlchemy et session.
- `app/models.py` : utilisateurs et graphe pédagogique.
- `app/security.py` : bcrypt et JWT.
- `app/deps.py` : dépendance d’authentification.
- `app/seed.py` : contenu Python Academy idempotent.
- `app/learning_service.py` : corrections, progression et rewards XP.
- `app/routers/` : endpoints auth, health et learning.
- `migrations/` : schéma versionné avec Alembic.

## Décisions

- Les secrets restent côté serveur.
- Les mots de passe ne sont jamais stockés en clair.
- Les corrections et explications ne sont exposées qu’après soumission d’un exercice.
- Les completion et transactions XP sont idempotentes pour éviter les doubles récompenses.
- Les fonctionnalités non disponibles sont marquées avec leur phase dans l’interface.
- PostgreSQL est le stockage principal ; Redis est prêt pour le cache et les quotas des phases suivantes.

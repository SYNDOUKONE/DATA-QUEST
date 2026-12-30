# Architecture DATA QUEST — Phase 1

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

- `app/` : pages publiques, authentification et tableau de bord.
- `components/` : shell responsive, provider d’authentification, QUESTY et composants UI.
- `lib/api.ts` : client HTTP typé.
- `types/` : contrats TypeScript partagés avec l’API.

## Modules backend

- `app/config.py` : configuration par variables d’environnement.
- `app/database.py` : engine SQLAlchemy et session.
- `app/models.py` : modèle `User`.
- `app/security.py` : bcrypt et JWT.
- `app/deps.py` : dépendance d’authentification.
- `app/routers/` : endpoints auth et health.
- `migrations/` : schéma versionné avec Alembic.

## Décisions

- Les secrets restent côté serveur.
- Les mots de passe ne sont jamais stockés en clair.
- Les fonctionnalités non disponibles sont marquées avec leur phase dans l’interface.
- Le frontend ne contient aucun contournement d’authentification ou de paiement.
- PostgreSQL est le stockage principal ; Redis est prêt pour le cache et les quotas des phases suivantes.
